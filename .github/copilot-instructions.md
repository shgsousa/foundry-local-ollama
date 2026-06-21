# Foundry Local Ollama - Copilot Instructions

## Project Overview

Foundry Local Ollama is an OpenAI-compatible API server that wraps Microsoft Foundry Local, translating OpenAI API requests to Foundry Local format. It provides both:
- **FastAPI HTTP Server** on port 11545 with `/v1/` endpoints (chat completions, completions, models, embeddings)
- **CLI Tool (`flollama`)** with Ollama-compatible commands (serve, run, list, show)

The system automatically detects and starts Foundry Local when needed.

## Build, Test, and Lint Commands

### Setup
```bash
# Install dependencies
pip install -e .

# Install development dependencies
pip install -e ".[dev]"
```

### Testing
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov

# Run specific test file
pytest tests/test_client.py

# Run specific test
pytest tests/test_client.py::test_name
```

### Code Formatting & Linting
```bash
# Format code
black foundry_local_ollama

# Check with ruff
ruff check foundry_local_ollama

# Type check
mypy foundry_local_ollama
```

### Running the Server
```bash
# Via Python directly
python main.py

# Via CLI with auto-start
flollama serve --auto-start-foundry

# Via CLI without auto-start
flollama serve
```

## Architecture

### Core Components

1. **FastAPI Server** (`foundry_local_ollama/api/app.py`)
   - Entry point: `/v1/chat/completions`, `/v1/completions`, `/v1/models`, `/v1/embeddings`
   - Async request handling with streaming support
   - Request/response translation between OpenAI and Foundry Local formats

2. **Foundry Local Client** (`foundry_local_ollama/foundry/client.py`)
   - HTTP client for Foundry Local API
   - Model caching with configurable refresh interval (default: 300s)
   - Async context manager pattern for lifecycle management

3. **Configuration** (`foundry_local_ollama/config.py`)
   - YAML file loading with defaults
   - Environment variable override support (prefix: `FOUNDRY_OLLAMA_`)
   - Nested config classes: `ServerConfig`, `FoundryLocalConfig`, `LoggingConfig`

4. **CLI Tool** (`foundry_local_ollama/cli.py`)
   - Click-based command structure
   - Rich library for formatted terminal output
   - Auto-detection of Foundry Local server
   - Commands: `serve`, `run`, `list`, `show`

5. **Models** (`foundry_local_ollama/models/`)
   - OpenAI-compatible data models (Pydantic)
   - Message, completion, and embedding schemas
   - Error response models

### Data Flow

```
OpenAI Client → FastAPI Server → Request Translation → Foundry Local Client
                                                              ↓
                    Foundry Local API ← HTTP
                                                              ↑
                OpenAI Client ← FastAPI Server ← Response Translation
```

### Key Design Patterns

- **Async throughout**: All I/O operations use async/await
- **Context managers**: `FoundryLocalClient` uses `__aenter__`/`__aexit__` pattern
- **Model caching**: Models are cached to reduce API calls; refresh controlled by interval
- **Lifespan management**: FastAPI lifespan context manager for startup/shutdown

## Key Conventions

### File Organization
- **`foundry_local_ollama/api/`**: HTTP endpoint handlers
- **`foundry_local_ollama/foundry/`**: Foundry Local API communication
- **`foundry_local_ollama/models/`**: Pydantic data models
- **`foundry_local_ollama/utils/`**: Helper utilities (server detection, formatting)
- **Tests**: Located in `tests/` with `conftest.py` for fixtures

### Type Hints
- **Mandatory**: All functions and methods must include type hints (`disallow_untyped_defs = true` in mypy config)
- **Python 3.12+ syntax**: Use `|` for unions instead of `Union[]`, `list[]` instead of `List[]`
- **Optional types**: Use `X | None` instead of `Optional[X]`

### Logging
- All modules use `logger = logging.getLogger(__name__)`
- Log level configured in `config.logging.level`
- Use `logger.info()`, `logger.warning()`, `logger.error()` with descriptive messages

### Async Patterns
- Async functions use `async def` and `await`
- HTTP client is `httpx.AsyncClient` with configured limits
- Use `asyncio.Lock()` for thread-safe operations (e.g., model cache)

### Configuration
- Primary source: `config.yaml` file with fallback defaults
- Environment variables override file config: `FOUNDRY_OLLAMA_<nested_path>` (e.g., `FOUNDRY_OLLAMA_SERVER__PORT=8000`)
- Config is passed to app on startup and available via `app.state.app_state.config`

### Error Handling
- API errors return `ErrorResponse` model with consistent format
- HTTP exceptions use FastAPI's `HTTPException`
- Graceful degradation when Foundry Local is unavailable

### Streaming
- Chat completions support streaming via `stream=true`
- Streaming responses use FastAPI `StreamingResponse` with `application/x-ndjson` content type
- Each event is a JSON line with `ChatCompletionChunk` structure

## Testing Notes

- Tests use `pytest` with `pytest-asyncio` for async support
- Fixtures configured in `tests/conftest.py` (anyio backend)
- Mock external dependencies (Foundry Local API) in test fixtures
- Use type hints in test functions and fixtures

## Code Style

- **Line length**: 100 characters (Black and Ruff)
- **Docstrings**: Use triple quotes for module, class, and function docstrings
- **Minimal comments**: Add only when non-obvious; code should be self-explanatory
- **Import order**: Standard library, third-party, local imports (maintained by formatter)

## When Adding New Features

1. **New API endpoints**: Add route to `foundry_local_ollama/api/app.py`, create Pydantic models in `models/`
2. **New config options**: Add fields to appropriate config class in `config.py`
3. **New CLI commands**: Add Click command to `cli.py` using `@click.command()` decorator
4. **New utilities**: Place in `foundry_local_ollama/utils/` with appropriate module names
5. **Always include**: Type hints, docstrings, logging, and tests

## Dependencies

- **Web**: FastAPI, uvicorn, httpx
- **Config**: pydantic, pydantic-settings, PyYAML
- **CLI**: Click, Rich
- **SDK**: foundry-local-sdk, openai
- **Dev**: pytest, pytest-asyncio, pytest-cov, black, ruff, mypy

## Known Limitations & Design Decisions

### Device Information Metadata
The Foundry SDK only exposes one variant per model (the default/current variant) and doesn't provide access to alternative hardware implementations (GPU, NPU variants). The complete device mapping is available in the native `foundry model list` command but not through the SDK API.

**Current Approach:**
- For cached/downloaded models: Device info extracted from HTTP API model IDs (accurate)
- For non-cached models: SDK default variant used (typically CPU)
- See `CONSISTENCY_FIXES_IMPLEMENTED.md` for technical details

**User Guidance:**
If you need to see all device variants for models, use:
```bash
foundry model list      # Shows GPU/NPU/CPU assignments for all models
flollama list           # Shows device info for cached models, defaults for others
```

### HTTP API Model Listing
The `/v1/models` HTTP endpoint returns only cached/downloaded models, not the full catalog. This is by design in the Foundry architecture - the complete catalog is managed separately from downloaded models.

## Related Documentation

- `CONSISTENCY_FIXES_IMPLEMENTED.md` - Data consistency fixes and SDK limitations
- `DATA_CONSISTENCY_ANALYSIS.md` - Detailed analysis of data inconsistencies between tools
