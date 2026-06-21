"""FastAPI application with OpenAI-compatible endpoints"""

import asyncio
import json
import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse

from foundry_local_ollama.api.ollama import router as ollama_router
from foundry_local_ollama.config import Config
from foundry_local_ollama.foundry import FoundryLocalClient
from foundry_local_ollama.foundry.model_manager import ModelLifecycleManager
from foundry_local_ollama.models import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatCompletionStreamResponse,
    CompletionRequest,
    CompletionResponse,
    EmbeddingRequest,
    EmbeddingResponse,
    ErrorResponse,
    ModelList,
)
from foundry_local_ollama.models.openai import (
    ChatCompletionChoice,
    ChatCompletionChunk,
    ChatMessage,
    CompletionChoice,
    EmbeddingData,
    ErrorDetail,
    Usage,
)

logger = logging.getLogger(__name__)


class AppState:
    """Application state"""

    def __init__(self, config: Config):
        self.config = config
        self.foundry_client: FoundryLocalClient | None = None
        self.lifecycle_manager: ModelLifecycleManager | None = None


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager"""
    state: AppState = app.state.app_state

    # Startup
    logger.info("Starting Foundry Local Ollama server...")
    state.foundry_client = FoundryLocalClient(state.config.foundry_local)
    await state.foundry_client.start()

    from foundry_local_ollama.utils.server import get_foundry_manager
    state.lifecycle_manager = ModelLifecycleManager(
        foundry_manager=get_foundry_manager(),
    )
    await state.lifecycle_manager.start()

    # Preload model catalogue
    try:
        models = await state.foundry_client.get_models()
        logger.info(f"Loaded {len(models)} models from Foundry Local")
    except Exception as e:
        logger.error(f"Failed to preload models: {e}")

    yield

    # Shutdown
    logger.info("Shutting down Foundry Local Ollama server...")
    if state.lifecycle_manager:
        await state.lifecycle_manager.stop()
    if state.foundry_client:
        await state.foundry_client.close()


def create_app(config: Config) -> FastAPI:
    """Create and configure FastAPI application"""
    app = FastAPI(
        title="Foundry Local Ollama",
        description="OpenAI-compatible API using Microsoft Foundry Local",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Store config in app state
    app.state.app_state = AppState(config)

    # Ollama-compatible routes
    app.include_router(ollama_router)

    # Exception handler
    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        error_response = ErrorResponse(
            error=ErrorDetail(
                message=str(exc),
                type="internal_error",
                code="internal_error",
            )
        )
        return JSONResponse(
            status_code=500,
            content=error_response.model_dump(),
        )

    # Routes
    @app.get("/")
    async def root() -> dict[str, str]:
        """Root endpoint"""
        return {
            "message": "Foundry Local Ollama API",
            "version": "0.1.0",
            "status": "running",
        }

    @app.get("/health")
    async def health() -> dict[str, str]:
        """Health check endpoint"""
        return {"status": "healthy"}

    @app.get("/v1/models")
    async def list_models() -> ModelList:
        """List available models"""
        state: AppState = app.state.app_state
        if not state.foundry_client:
            raise HTTPException(status_code=503, detail="Foundry Local client not initialized")

        try:
            models = await state.foundry_client.get_models()
            return ModelList(data=models)
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to list models: {str(e)}")

    @app.post("/v1/chat/completions", response_model=None)
    async def chat_completions(
        request: ChatCompletionRequest,
    ) -> ChatCompletionResponse | StreamingResponse:
        """Create chat completion"""
        state: AppState = app.state.app_state
        if not state.foundry_client:
            raise HTTPException(status_code=503, detail="Foundry Local client not initialized")

        # Validate model exists
        try:
            models = await state.foundry_client.get_models()
            model_ids = [m.id for m in models]
            if request.model not in model_ids:
                raise HTTPException(
                    status_code=404,
                    detail=f"Model '{request.model}' not found. Available models: {model_ids}",
                )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to validate model: {e}")
            # Continue anyway - model might be valid but cache failed

        messages = [msg.model_dump() for msg in request.messages]

        # Handle streaming
        if request.stream:
            return StreamingResponse(
                stream_chat_completion(
                    state.foundry_client,
                    request.model,
                    messages,
                    request,
                ),
                media_type="text/event-stream",
            )

        # Non-streaming
        try:
            response_data = await state.foundry_client.chat_completion(
                model=request.model,
                messages=messages,
                temperature=request.temperature,
                top_p=request.top_p,
                max_tokens=request.max_tokens,
                stop=request.stop,
                presence_penalty=request.presence_penalty,
                frequency_penalty=request.frequency_penalty,
            )

            # Convert Foundry Local response to OpenAI format
            return convert_chat_completion_response(response_data)

        except Exception as e:
            logger.error(f"Chat completion failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.post("/v1/completions")
    async def completions(request: CompletionRequest) -> CompletionResponse:
        """Create text completion"""
        state: AppState = app.state.app_state
        if not state.foundry_client:
            raise HTTPException(status_code=503, detail="Foundry Local client not initialized")

        try:
            response_data = await state.foundry_client.completion(
                model=request.model,
                prompt=request.prompt,
                temperature=request.temperature,
                top_p=request.top_p,
                max_tokens=request.max_tokens,
                stop=request.stop,
                presence_penalty=request.presence_penalty,
                frequency_penalty=request.frequency_penalty,
            )

            return convert_completion_response(response_data)

        except Exception as e:
            logger.error(f"Completion failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.post("/v1/embeddings")
    async def embeddings(request: EmbeddingRequest) -> EmbeddingResponse:
        """Create embeddings"""
        state: AppState = app.state.app_state
        if not state.foundry_client:
            raise HTTPException(status_code=503, detail="Foundry Local client not initialized")

        try:
            response_data = await state.foundry_client.embeddings(
                model=request.model,
                input_text=request.input,
            )

            return convert_embedding_response(response_data)

        except Exception as e:
            logger.error(f"Embedding failed: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    return app


async def stream_chat_completion(
    client: FoundryLocalClient,
    model: str,
    messages: list[dict[str, Any]],
    request: ChatCompletionRequest,
) -> AsyncGenerator[str, None]:
    """Stream chat completion responses"""
    try:
        request_id = f"chatcmpl-{uuid.uuid4().hex[:12]}"
        created = int(time.time())

        async for chunk_data in client.chat_completion_stream(
            model=model,
            messages=messages,
            temperature=request.temperature,
            top_p=request.top_p,
            max_tokens=request.max_tokens,
            stop=request.stop,
        ):
            # Convert to OpenAI streaming format
            chunk = convert_chat_completion_chunk(chunk_data, request_id, created, model)

            # Send as SSE
            yield f"data: {chunk.model_dump_json()}\n\n"

        # Send [DONE]
        yield "data: [DONE]\n\n"

    except Exception as e:
        logger.error(f"Streaming failed: {e}")
        error = ErrorResponse(
            error=ErrorDetail(message=str(e), type="internal_error")
        )
        yield f"data: {error.model_dump_json()}\n\n"


def convert_chat_completion_response(data: dict[str, Any]) -> ChatCompletionResponse:
    """Convert Foundry Local response to OpenAI format"""
    # If already in OpenAI format, parse it
    if "choices" in data and "usage" in data:
        choices = [
            ChatCompletionChoice(
                index=choice["index"],
                message=ChatMessage(**choice["message"]),
                finish_reason=choice.get("finish_reason"),
            )
            for choice in data["choices"]
        ]
        usage = Usage(**data["usage"])

        return ChatCompletionResponse(
            id=data.get("id", f"chatcmpl-{uuid.uuid4().hex[:12]}"),
            created=data.get("created", int(time.time())),
            model=data["model"],
            choices=choices,
            usage=usage,
        )

    # Handle custom Foundry Local format (adjust as needed)
    raise NotImplementedError("Custom Foundry Local response format conversion not implemented")


def convert_chat_completion_chunk(
    data: dict[str, Any], request_id: str, created: int, model: str
) -> ChatCompletionStreamResponse:
    """Convert streaming chunk to OpenAI format"""
    if "choices" in data:
        choices = [
            ChatCompletionChunk(
                index=choice["index"],
                delta=choice.get("delta", {}),
                finish_reason=choice.get("finish_reason"),
            )
            for choice in data["choices"]
        ]
    else:
        # Fallback if format is different
        choices = [
            ChatCompletionChunk(
                index=0,
                delta={"content": data.get("content", "")},
                finish_reason=data.get("finish_reason"),
            )
        ]

    return ChatCompletionStreamResponse(
        id=data.get("id", request_id),
        created=data.get("created", created),
        model=data.get("model", model),
        choices=choices,
    )


def convert_completion_response(data: dict[str, Any]) -> CompletionResponse:
    """Convert Foundry Local completion response to OpenAI format"""
    if "choices" in data and "usage" in data:
        choices = [
            CompletionChoice(
                index=choice["index"],
                text=choice["text"],
                finish_reason=choice.get("finish_reason"),
            )
            for choice in data["choices"]
        ]
        usage = Usage(**data["usage"])

        return CompletionResponse(
            id=data.get("id", f"cmpl-{uuid.uuid4().hex[:12]}"),
            created=data.get("created", int(time.time())),
            model=data["model"],
            choices=choices,
            usage=usage,
        )

    raise NotImplementedError("Custom Foundry Local completion format conversion not implemented")


def convert_embedding_response(data: dict[str, Any]) -> EmbeddingResponse:
    """Convert Foundry Local embedding response to OpenAI format"""
    if "data" in data and "usage" in data:
        embeddings = [
            EmbeddingData(
                index=item["index"],
                embedding=item["embedding"],
            )
            for item in data["data"]
        ]
        usage = Usage(**data["usage"])

        return EmbeddingResponse(
            data=embeddings,
            model=data["model"],
            usage=usage,
        )

    raise NotImplementedError("Custom Foundry Local embedding format conversion not implemented")
