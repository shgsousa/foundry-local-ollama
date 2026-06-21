"""Ollama-compatible API routes."""

import asyncio
import json
import logging
import time
from datetime import datetime, timezone
from typing import Any, AsyncGenerator, Optional

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import StreamingResponse

from foundry_local_ollama.models.ollama import (
    ChatRequest,
    ChatResponse,
    CopyRequest,
    CreateRequest,
    DeleteRequest,
    EmbedRequest,
    EmbedResponse,
    EmbeddingsRequest,
    EmbeddingsResponse,
    GenerateRequest,
    GenerateResponse,
    ModelDetails,
    ModelInfo,
    OllamaChatMessage,
    PSResponse,
    PullRequest,
    RunningModel,
    ShowRequest,
    ShowResponse,
    TagsResponse,
    VersionResponse,
)
from foundry_local_ollama.foundry.model_manager import parse_keep_alive
from foundry_local_ollama.utils.server import (
    extract_size_from_name,
    get_all_models_sdk,
    get_foundry_manager,
    get_model_info_sdk,
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Reported to clients as the Ollama version — keeps third-party tools happy.
_OLLAMA_VERSION = "0.5.1"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


def _normalize(model_name: str) -> str:
    """Strip the :latest tag so callers can use either form."""
    return model_name.removesuffix(":latest")


def _options_to_openai(options: Any) -> dict[str, Any]:
    """Map Ollama ModelOptions fields to OpenAI-compatible params."""
    if options is None:
        return {}
    params: dict[str, Any] = {}
    mapping = {
        "temperature": "temperature",
        "top_p": "top_p",
        "presence_penalty": "presence_penalty",
        "frequency_penalty": "frequency_penalty",
        "seed": "seed",
    }
    for src, dst in mapping.items():
        v = getattr(options, src, None)
        if v is not None:
            params[dst] = v
    if getattr(options, "num_predict", None) is not None:
        params["max_tokens"] = options.num_predict
    if getattr(options, "stop", None):
        params["stop"] = options.stop
    return params


def _keep_alive_ttl(keep_alive: Optional[str]) -> Optional[int]:
    """Return TTL in seconds to pass to Foundry in inference requests, or None for forever."""
    seconds = parse_keep_alive(keep_alive)
    if seconds == float("inf"):
        return None
    if seconds <= 0:
        return None  # 0 = unload after request handled separately
    return int(seconds)


def _model_details(alias: str) -> ModelDetails:
    family = alias.split("-")[0] if alias else ""
    return ModelDetails(
        format="gguf",
        family=family,
        families=[family] if family else [],
        parameter_size=extract_size_from_name(alias) or "",
        quantization_level="",
    )


def _state(request: Request):
    return request.app.state.app_state


# ---------------------------------------------------------------------------
# Version
# ---------------------------------------------------------------------------


@router.get("/api/version")
async def version() -> VersionResponse:
    return VersionResponse(version=_OLLAMA_VERSION)


# ---------------------------------------------------------------------------
# Model catalogue
# ---------------------------------------------------------------------------


@router.get("/api/tags")
async def list_tags() -> TagsResponse:
    """Return locally cached (downloaded) models."""
    models_data = get_all_models_sdk()
    result: list[ModelInfo] = []

    for m in models_data:
        if not m.get("is_cached"):
            continue

        alias = m.get("alias", "")
        size_bytes = int((m.get("file_size_mb") or 0) * 1024 * 1024)
        created_at = m.get("created_at")
        modified_at = (
            datetime.fromtimestamp(created_at, tz=timezone.utc).isoformat()
            if created_at
            else _now_iso()
        )

        result.append(
            ModelInfo(
                name=f"{alias}:latest",
                model=f"{alias}:latest",
                modified_at=modified_at,
                size=size_bytes,
                digest=f"sha256:{'0' * 64}",
                details=_model_details(alias),
            )
        )

    return TagsResponse(models=result)


@router.post("/api/show")
async def show_model(req: ShowRequest) -> ShowResponse:
    alias = _normalize(req.model)
    info = get_model_info_sdk(alias)
    if not info:
        raise HTTPException(status_code=404, detail=f"model '{req.model}' not found")

    modelfile = f"# Modelfile generated for {alias}\nFROM {alias}\n"
    if info.get("context_length"):
        modelfile += f"\nPARAMETER num_ctx {info['context_length']}\n"

    model_info: dict[str, Any] = {
        "general.architecture": info.get("model_type", ""),
        "general.file_type": 2,
        "general.parameter_count": 0,
    }
    if req.verbose:
        model_info.update(
            {
                "foundry.id": info.get("id"),
                "foundry.file_size_mb": info.get("file_size_mb"),
                "foundry.context_length": info.get("context_length"),
                "foundry.device": info.get("device"),
                "foundry.provider_type": info.get("provider_type"),
            }
        )

    caps = info.get("capabilities") or []
    cap_list = [str(c) for c in caps] if isinstance(caps, list) else []

    return ShowResponse(
        modelfile=modelfile,
        details=_model_details(alias),
        model_info=model_info,
        capabilities=cap_list,
    )


@router.get("/api/ps")
async def list_running(request: Request) -> PSResponse:
    """Return models currently loaded in memory."""
    lifecycle = _state(request).lifecycle_manager
    loaded = lifecycle.get_loaded_models()
    running: list[RunningModel] = [
        RunningModel(
            name=f"{m.alias}:latest",
            model=f"{m.alias}:latest",
            size=m.size_bytes,
            digest=m.digest,
            details=_model_details(m.alias),
            expires_at=m.expires_at_iso(),
            size_vram=0,
        )
        for m in loaded
    ]
    return PSResponse(models=running)


# ---------------------------------------------------------------------------
# Model management
# ---------------------------------------------------------------------------


@router.post("/api/pull")
async def pull_model(req: PullRequest) -> Any:
    """Download a model via the Foundry CLI."""
    alias = _normalize(req.model)

    async def _stream() -> AsyncGenerator[str, None]:
        yield json.dumps({"status": f"pulling {alias}"}) + "\n"
        try:
            proc = await asyncio.create_subprocess_exec(
                "foundry",
                "model",
                "download",
                alias,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
            )
            async for line in proc.stdout:  # type: ignore[union-attr]
                text = line.decode(errors="replace").strip()
                if text:
                    yield json.dumps({"status": text}) + "\n"
            await proc.wait()
            if proc.returncode == 0:
                yield json.dumps({"status": "success"}) + "\n"
            else:
                yield json.dumps({"status": "error", "error": "download failed"}) + "\n"
        except Exception as exc:
            yield json.dumps({"status": "error", "error": str(exc)}) + "\n"

    if not req.stream:
        import subprocess

        try:
            result = subprocess.run(
                ["foundry", "model", "download", alias],
                capture_output=True,
                text=True,
                timeout=600,
            )
            if result.returncode != 0:
                raise HTTPException(status_code=500, detail=result.stderr or "download failed")
            return {"status": "success"}
        except subprocess.TimeoutExpired:
            raise HTTPException(status_code=500, detail="download timed out")

    return StreamingResponse(_stream(), media_type="application/x-ndjson")


@router.delete("/api/delete")
async def delete_model(req: DeleteRequest) -> Response:
    """Remove a model from the Foundry cache."""
    alias = _normalize(req.model)
    manager = get_foundry_manager()
    if not manager:
        raise HTTPException(status_code=500, detail="Foundry SDK not available")

    try:
        models = manager.catalog.list_models()
        if not any(m.alias == alias for m in models):
            raise HTTPException(status_code=404, detail=f"model '{req.model}' not found")

        for method_name in ("delete_model", "remove_model"):
            if hasattr(manager, method_name):
                getattr(manager, method_name)(alias)
                return Response(status_code=200)

        # Fallback to CLI
        import subprocess

        subprocess.run(["foundry", "model", "remove", alias], capture_output=True)
        return Response(status_code=200)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/api/copy")
async def copy_model(_req: CopyRequest) -> Response:
    raise HTTPException(status_code=501, detail="model copying is not supported by Foundry Local")


@router.post("/api/push")
async def push_model() -> Response:
    raise HTTPException(status_code=501, detail="model pushing is not supported by Foundry Local")


@router.post("/api/create")
async def create_model(_req: CreateRequest) -> Response:
    raise HTTPException(
        status_code=501, detail="model creation is not supported by Foundry Local"
    )


# ---------------------------------------------------------------------------
# Blobs
# ---------------------------------------------------------------------------


@router.head("/api/blobs/{digest}")
async def check_blob(digest: str) -> Response:  # noqa: ARG001
    return Response(status_code=404)


@router.post("/api/blobs/{digest}")
async def push_blob(digest: str) -> Response:  # noqa: ARG001
    raise HTTPException(status_code=501, detail="blob push is not supported by Foundry Local")


# ---------------------------------------------------------------------------
# Inference — /api/generate
# ---------------------------------------------------------------------------


@router.post("/api/generate")
async def generate(req: GenerateRequest, request: Request) -> Any:
    state = _state(request)
    alias = _normalize(req.model)

    t_load_start = time.time_ns()
    await state.lifecycle_manager.ensure_loaded(alias, req.keep_alive)
    load_duration = time.time_ns() - t_load_start

    messages: list[dict[str, Any]] = []
    if req.system:
        messages.append({"role": "system", "content": req.system})
    messages.append({"role": "user", "content": req.prompt})

    params = _options_to_openai(req.options)
    if req.format == "json":
        params["response_format"] = {"type": "json_object"}
    elif isinstance(req.format, dict):
        params["response_format"] = {"type": "json_schema", "json_schema": req.format}
    ttl = _keep_alive_ttl(req.keep_alive)
    if ttl is not None:
        params["ttl"] = ttl

    t_start = time.time_ns()

    if req.stream:
        return StreamingResponse(
            _stream_generate(state, alias, messages, params, load_duration, t_start),
            media_type="application/x-ndjson",
        )

    try:
        data = await state.foundry_client.chat_completion(
            model=alias, messages=messages, **params
        )
        t_end = time.time_ns()

        content = ""
        if data.get("choices"):
            content = data["choices"][0].get("message", {}).get("content") or ""
        usage = data.get("usage", {})

        await state.lifecycle_manager.post_request_cleanup(alias)
        return GenerateResponse(
            model=alias,
            created_at=_now_iso(),
            response=content,
            done=True,
            done_reason="stop",
            total_duration=t_end - t_start,
            load_duration=load_duration,
            prompt_eval_count=usage.get("prompt_tokens", 0),
            prompt_eval_duration=0,
            eval_count=usage.get("completion_tokens", 0),
            eval_duration=t_end - t_start - load_duration,
        )
    except Exception as exc:
        logger.error("Generate failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc


async def _stream_generate(
    state: Any,
    alias: str,
    messages: list[dict[str, Any]],
    params: dict[str, Any],
    load_duration: int,
    t_start: int,
) -> AsyncGenerator[str, None]:
    token_count = 0
    try:
        async for chunk in state.foundry_client.chat_completion_stream(
            model=alias, messages=messages, **params
        ):
            content = ""
            if chunk.get("choices"):
                delta = chunk["choices"][0].get("delta", {})
                content = delta.get("content") or ""
                if content:
                    token_count += 1

            if content:
                yield (
                    json.dumps(
                        {
                            "model": alias,
                            "created_at": _now_iso(),
                            "response": content,
                            "done": False,
                        }
                    )
                    + "\n"
                )

        t_end = time.time_ns()
        yield (
            json.dumps(
                {
                    "model": alias,
                    "created_at": _now_iso(),
                    "response": "",
                    "done": True,
                    "done_reason": "stop",
                    "total_duration": t_end - t_start,
                    "load_duration": load_duration,
                    "prompt_eval_count": 0,
                    "prompt_eval_duration": 0,
                    "eval_count": token_count,
                    "eval_duration": t_end - t_start - load_duration,
                }
            )
            + "\n"
        )
    except Exception as exc:
        logger.error("Streaming generate failed: %s", exc)
        yield (
            json.dumps(
                {
                    "model": alias,
                    "created_at": _now_iso(),
                    "response": "",
                    "done": True,
                    "error": str(exc),
                }
            )
            + "\n"
        )
    finally:
        await state.lifecycle_manager.post_request_cleanup(alias)


# ---------------------------------------------------------------------------
# Inference — /api/chat
# ---------------------------------------------------------------------------


@router.post("/api/chat")
async def chat(req: ChatRequest, request: Request) -> Any:
    state = _state(request)
    alias = _normalize(req.model)

    t_load_start = time.time_ns()
    await state.lifecycle_manager.ensure_loaded(alias, req.keep_alive)
    load_duration = time.time_ns() - t_load_start

    messages: list[dict[str, Any]] = []
    for msg in req.messages:
        m: dict[str, Any] = {"role": msg.role}
        if msg.images:
            m["content"] = [
                {"type": "text", "text": msg.content},
                *[
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{img}"},
                    }
                    for img in msg.images
                ],
            ]
        else:
            m["content"] = msg.content
        if msg.tool_calls:
            m["tool_calls"] = msg.tool_calls
        messages.append(m)

    params = _options_to_openai(req.options)
    if req.format == "json":
        params["response_format"] = {"type": "json_object"}
    elif isinstance(req.format, dict):
        params["response_format"] = {"type": "json_schema", "json_schema": req.format}
    if req.tools:
        params["tools"] = req.tools
    ttl = _keep_alive_ttl(req.keep_alive)
    if ttl is not None:
        params["ttl"] = ttl

    t_start = time.time_ns()

    if req.stream:
        return StreamingResponse(
            _stream_chat(state, alias, messages, params, load_duration, t_start),
            media_type="application/x-ndjson",
        )

    try:
        data = await state.foundry_client.chat_completion(
            model=alias, messages=messages, **params
        )
        t_end = time.time_ns()

        content = ""
        tool_calls: Optional[list] = None
        if data.get("choices"):
            msg_data = data["choices"][0].get("message", {})
            content = msg_data.get("content") or ""
            tool_calls = msg_data.get("tool_calls")

        usage = data.get("usage", {})
        resp_msg = OllamaChatMessage(role="assistant", content=content)
        if tool_calls:
            resp_msg.tool_calls = tool_calls

        await state.lifecycle_manager.post_request_cleanup(alias)
        return ChatResponse(
            model=alias,
            created_at=_now_iso(),
            message=resp_msg,
            done=True,
            done_reason="stop",
            total_duration=t_end - t_start,
            load_duration=load_duration,
            prompt_eval_count=usage.get("prompt_tokens", 0),
            prompt_eval_duration=0,
            eval_count=usage.get("completion_tokens", 0),
            eval_duration=t_end - t_start - load_duration,
        )
    except Exception as exc:
        logger.error("Chat failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc


async def _stream_chat(
    state: Any,
    alias: str,
    messages: list[dict[str, Any]],
    params: dict[str, Any],
    load_duration: int,
    t_start: int,
) -> AsyncGenerator[str, None]:
    token_count = 0
    try:
        async for chunk in state.foundry_client.chat_completion_stream(
            model=alias, messages=messages, **params
        ):
            content = ""
            if chunk.get("choices"):
                delta = chunk["choices"][0].get("delta", {})
                content = delta.get("content") or ""
                if content:
                    token_count += 1

            if content:
                yield (
                    json.dumps(
                        {
                            "model": alias,
                            "created_at": _now_iso(),
                            "message": {"role": "assistant", "content": content},
                            "done": False,
                        }
                    )
                    + "\n"
                )

        t_end = time.time_ns()
        yield (
            json.dumps(
                {
                    "model": alias,
                    "created_at": _now_iso(),
                    "message": {"role": "assistant", "content": ""},
                    "done": True,
                    "done_reason": "stop",
                    "total_duration": t_end - t_start,
                    "load_duration": load_duration,
                    "prompt_eval_count": 0,
                    "prompt_eval_duration": 0,
                    "eval_count": token_count,
                    "eval_duration": t_end - t_start - load_duration,
                }
            )
            + "\n"
        )
    except Exception as exc:
        logger.error("Streaming chat failed: %s", exc)
        yield (
            json.dumps(
                {
                    "model": alias,
                    "created_at": _now_iso(),
                    "message": {"role": "assistant", "content": ""},
                    "done": True,
                    "error": str(exc),
                }
            )
            + "\n"
        )
    finally:
        await state.lifecycle_manager.post_request_cleanup(alias)


# ---------------------------------------------------------------------------
# Embeddings
# ---------------------------------------------------------------------------


@router.post("/api/embed")
async def embed(req: EmbedRequest, request: Request) -> EmbedResponse:
    state = _state(request)
    alias = _normalize(req.model)

    t_load_start = time.time_ns()
    await state.lifecycle_manager.ensure_loaded(alias, req.keep_alive)
    load_duration = time.time_ns() - t_load_start

    inputs = req.input if isinstance(req.input, list) else [req.input]
    t_start = time.time_ns()

    try:
        # Send all inputs; Foundry may not support batching — fall back to one-by-one
        try:
            data = await state.foundry_client.embeddings(model=alias, input_text=inputs)
            embeddings = _extract_embeddings(data)
        except Exception:
            # Fallback: one request per input
            embeddings = []
            for text in inputs:
                d = await state.foundry_client.embeddings(model=alias, input_text=text)
                embeddings.extend(_extract_embeddings(d))

        t_end = time.time_ns()
        usage = data.get("usage", {}) if isinstance(data, dict) else {}

        await state.lifecycle_manager.post_request_cleanup(alias)
        return EmbedResponse(
            model=alias,
            embeddings=embeddings,
            total_duration=t_end - t_start,
            load_duration=load_duration,
            prompt_eval_count=usage.get("prompt_tokens", len(inputs)),
        )
    except Exception as exc:
        logger.error("Embed failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/api/embeddings")
async def embeddings_deprecated(req: EmbeddingsRequest, request: Request) -> EmbeddingsResponse:
    """Deprecated — superseded by /api/embed."""
    state = _state(request)
    alias = _normalize(req.model)

    await state.lifecycle_manager.ensure_loaded(alias, req.keep_alive)

    try:
        data = await state.foundry_client.embeddings(model=alias, input_text=req.prompt)
        embedding = _extract_embeddings(data)
        single = embedding[0] if embedding else []

        await state.lifecycle_manager.post_request_cleanup(alias)
        return EmbeddingsResponse(embedding=single)
    except Exception as exc:
        logger.error("Embeddings failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc


def _extract_embeddings(data: dict) -> list[list[float]]:
    if "data" in data:
        return [item["embedding"] for item in data["data"] if "embedding" in item]
    if "embedding" in data:
        return [data["embedding"]]
    if "embeddings" in data:
        return data["embeddings"]
    return []
