# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install in editable mode (required before any other commands)
pip install -e .

# Install with dev dependencies
pip install -e ".[dev]"

# Run the server
python main.py
# or
flollama serve

# Run all tests
pytest

# Run a single test file
pytest tests/test_client.py

# Run a specific test
pytest tests/test_client.py::test_client_initialization

# Lint
ruff check .

# Format
black .

# Type check
mypy foundry_local_ollama/
```

## Architecture

This project is an OpenAI-compatible HTTP proxy that sits in front of **Microsoft Foundry Local** (a local AI inference runtime). It exposes the Foundry models via standard OpenAI API endpoints and provides an **Ollama-compatible CLI** (`flollama`).

### Data flow

```
OpenAI client / flollama CLI
    → FastAPI server :11434 (foundry_local_ollama/api/app.py)
    → FoundryLocalClient (foundry_local_ollama/foundry/client.py)
    → Foundry Local SDK / HTTP API :11454
    → Microsoft Foundry Local (local model runtime)
```

### Key design decisions

**Dual access to Foundry Local**: The `FoundryLocalClient` uses the `foundry-local-sdk` (Python package) as the primary path and falls back to the Foundry Local HTTP API at `http://localhost:11454`. The SDK is used for model catalog enumeration; direct HTTP is used for inference calls (chat, completions, embeddings).

**Model ID quirk**: The SDK returns model IDs with a version suffix (e.g., `phi-3-mini:4`), but the HTTP API omits the suffix (`phi-3-mini`). `_get_base_model_id()` in `utils/server.py` strips the suffix for cache-status lookups. Always use `_get_cached_model_ids_from_http()` for determining whether a model is downloaded — the SDK's `is_cached` property is unreliable.

**SDK initialization order matters**: `get_foundry_manager()` in `utils/server.py` must call `download_and_register_eps()` after creating the manager — this scans for NPU/GPU Execution Providers (Qualcomm QNN, DirectML). Without this step, device information is unavailable on models.

**Model cache (TTL)**: `FoundryLocalClient.get_models()` caches the model list in memory with a configurable TTL (`models_refresh_interval`, default 300s). It uses a double-checked locking pattern with `asyncio.Lock` to avoid thundering-herd on refresh.

### Module map

| Path | Responsibility |
|------|----------------|
| `foundry_local_ollama/api/app.py` | FastAPI app, all HTTP route handlers, response conversion functions |
| `foundry_local_ollama/foundry/client.py` | `FoundryLocalClient` — async HTTP client wrapping Foundry Local inference API with model caching |
| `foundry_local_ollama/utils/server.py` | SDK wrappers (`get_foundry_manager`, `get_all_models_sdk`, `get_model_info_sdk`), helper utilities |
| `foundry_local_ollama/models/openai.py` | All Pydantic request/response models (OpenAI schema) |
| `foundry_local_ollama/config.py` | `Config` (pydantic-settings); reads from `config.yaml` or env vars prefixed `FOUNDRY_OLLAMA_` with `__` as nested delimiter |
| `foundry_local_ollama/cli.py` | `flollama` Click CLI — `serve`, `run`, `list`, `show`, `pull`, `ps`, `stop` |
| `foundry_local_ollama/__main__.py` | `uvicorn` server startup; entry point for `python main.py` |

### Configuration

Config is loaded from (in priority order): explicit path → `config.yaml` / `config.yml` in CWD → `~/.foundry-local-ollama/config.yaml` → defaults.

Environment variables override file config using the pattern `FOUNDRY_OLLAMA_<SECTION>__<KEY>` (e.g., `FOUNDRY_OLLAMA_SERVER__PORT=11434`).

Key defaults:
- Server: `localhost:11434`
- Foundry Local backend: `http://localhost:11454`
- Request timeout: 300s
- `OLLAMA_HOST` env var overrides the server URL for the `flollama` CLI client

### Response conversion

The `app.py` conversion functions (`convert_chat_completion_response`, `convert_chat_completion_chunk`, etc.) assume Foundry Local already returns OpenAI-compatible JSON. If Foundry Local changes its response format, these functions need updating — they currently `raise NotImplementedError` for non-OpenAI formats rather than silently failing.
