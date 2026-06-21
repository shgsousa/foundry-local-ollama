"""Mock Foundry Local server for testing"""

import time
from typing import Any

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import uvicorn


app = FastAPI(title="Mock Foundry Local", version="0.1.0")


@app.get("/v1/models")
async def list_models() -> dict[str, list[dict[str, str]]]:
    """List available models"""
    return {
        "models": [
            {"id": "phi-3-mini", "name": "Phi-3 Mini"},
            {"id": "llama-3-8b", "name": "Llama 3 8B"},
            {"id": "mistral-7b", "name": "Mistral 7B"},
        ]
    }


@app.post("/v1/chat/completions")
async def chat_completions(request: dict[str, Any]) -> dict[str, Any] | StreamingResponse:
    """Handle chat completions"""
    model = request.get("model", "phi-3-mini")
    messages = request.get("messages", [])
    stream = request.get("stream", False)

    # Extract user message
    user_message = ""
    for msg in messages:
        if msg.get("role") == "user":
            user_message = msg.get("content", "")

    # Generate a simple response
    response_text = f"Mock response to: '{user_message}'"

    if stream:
        return StreamingResponse(
            stream_chat_response(model, response_text),
            media_type="text/event-stream",
        )

    # Non-streaming response
    return {
        "id": f"chatcmpl-{int(time.time())}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": response_text,
                },
                "finish_reason": "stop",
            }
        ],
        "usage": {
            "prompt_tokens": len(user_message.split()),
            "completion_tokens": len(response_text.split()),
            "total_tokens": len(user_message.split()) + len(response_text.split()),
        },
    }


async def stream_chat_response(model: str, text: str):
    """Stream chat completion response"""
    import json

    request_id = f"chatcmpl-{int(time.time())}"
    created = int(time.time())

    # Split text into words and stream them
    words = text.split()

    for i, word in enumerate(words):
        chunk = {
            "id": request_id,
            "object": "chat.completion.chunk",
            "created": created,
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "delta": {"content": word + (" " if i < len(words) - 1 else "")},
                    "finish_reason": None,
                }
            ],
        }
        yield f"data: {json.dumps(chunk)}\n\n"

        # Small delay to simulate streaming
        import asyncio
        await asyncio.sleep(0.1)

    # Final chunk with finish_reason
    final_chunk = {
        "id": request_id,
        "object": "chat.completion.chunk",
        "created": created,
        "model": model,
        "choices": [
            {
                "index": 0,
                "delta": {},
                "finish_reason": "stop",
            }
        ],
    }
    yield f"data: {json.dumps(final_chunk)}\n\n"
    yield "data: [DONE]\n\n"


@app.post("/v1/completions")
async def completions(request: dict[str, Any]) -> dict[str, Any]:
    """Handle text completions"""
    model = request.get("model", "phi-3-mini")
    prompt = request.get("prompt", "")

    if isinstance(prompt, list):
        prompt = " ".join(prompt)

    response_text = f"Mock completion for: '{prompt}'"

    return {
        "id": f"cmpl-{int(time.time())}",
        "object": "text_completion",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "text": response_text,
                "finish_reason": "stop",
            }
        ],
        "usage": {
            "prompt_tokens": len(prompt.split()),
            "completion_tokens": len(response_text.split()),
            "total_tokens": len(prompt.split()) + len(response_text.split()),
        },
    }


@app.post("/v1/embeddings")
async def embeddings(request: dict[str, Any]) -> dict[str, Any]:
    """Handle embeddings"""
    model = request.get("model", "phi-3-mini")
    input_text = request.get("input", "")

    if isinstance(input_text, str):
        input_text = [input_text]

    # Generate mock embeddings (random-ish but deterministic)
    embeddings_data = []
    for i, text in enumerate(input_text):
        # Simple hash-based embedding (not realistic, just for testing)
        embedding = [float((hash(text + str(j)) % 1000) / 1000) for j in range(1536)]
        embeddings_data.append(
            {
                "object": "embedding",
                "index": i,
                "embedding": embedding,
            }
        )

    total_tokens = sum(len(text.split()) for text in input_text)

    return {
        "object": "list",
        "data": embeddings_data,
        "model": model,
        "usage": {
            "prompt_tokens": total_tokens,
            "completion_tokens": 0,
            "total_tokens": total_tokens,
        },
    }


@app.get("/health")
async def health() -> dict[str, str]:
    """Health check"""
    return {"status": "healthy"}


def main():
    """Run mock Foundry Local server"""
    print("=" * 60)
    print("Mock Foundry Local Server")
    print("=" * 60)
    print("\nStarting server on http://localhost:8080")
    print("\nAvailable endpoints:")
    print("  GET  /v1/models")
    print("  POST /v1/chat/completions")
    print("  POST /v1/completions")
    print("  POST /v1/embeddings")
    print("  GET  /health")
    print("\nThis is a mock server for testing purposes.")
    print("=" * 60)
    print()

    uvicorn.run(
        app,
        host="localhost",
        port=8080,
        log_level="info",
    )


if __name__ == "__main__":
    main()
