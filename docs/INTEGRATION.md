# Foundry Local Integration Guide

## Overview

This document explains how the Foundry Local Ollama server integrates with Microsoft's Foundry Local system.

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                     Client Applications                       │
│  (OpenAI SDK, LangChain, Ollama-compatible tools, etc.)      │
└────────────────────────┬─────────────────────────────────────┘
                         │
                         │ OpenAI-compatible API
                         │ (HTTP/JSON on port 11545)
                         ▼
┌──────────────────────────────────────────────────────────────┐
│              Foundry Local Ollama Server                      │
│                                                                │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              FastAPI Application                       │   │
│  │  • OpenAI-compatible endpoints                        │   │
│  │  • Request validation                                 │   │
│  │  • Error handling                                     │   │
│  └────────────────┬──────────────────────────────────────┘   │
│                   │                                            │
│  ┌────────────────▼──────────────────────────────────────┐   │
│  │          Request Translator                            │   │
│  │  • Convert OpenAI format → Foundry Local format       │   │
│  │  • Parameter mapping                                  │   │
│  └────────────────┬──────────────────────────────────────┘   │
│                   │                                            │
│  ┌────────────────▼──────────────────────────────────────┐   │
│  │        Foundry Local Client                            │   │
│  │  • HTTP client (httpx)                                │   │
│  │  • Connection pooling                                 │   │
│  │  • Model catalog caching                              │   │
│  │  • Streaming support                                  │   │
│  └────────────────┬──────────────────────────────────────┘   │
│                   │                                            │
│  ┌────────────────▼──────────────────────────────────────┐   │
│  │         Response Formatter                             │   │
│  │  • Convert Foundry Local → OpenAI format              │   │
│  │  • Add metadata (id, timestamps)                      │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────────┬─────────────────────────────────────┘
                         │
                         │ Foundry Local API
                         │ (HTTP/JSON)
                         ▼
┌──────────────────────────────────────────────────────────────┐
│              Microsoft Foundry Local                          │
│  • Local model execution                                     │
│  • Model catalog                                             │
│  • Inference engine                                          │
└──────────────────────────────────────────────────────────────┘
```

## Foundry Local API Endpoints (Expected)

The client expects Foundry Local to expose these endpoints:

### 1. List Models
```http
GET /v1/models
```

**Expected Response:**
```json
{
  "models": [
    {"id": "phi-3-mini", "name": "Phi-3 Mini"},
    {"id": "llama-3-8b", "name": "Llama 3 8B"}
  ]
}
```

Or:
```json
["phi-3-mini", "llama-3-8b"]
```

### 2. Chat Completion
```http
POST /v1/chat/completions
Content-Type: application/json

{
  "model": "phi-3-mini",
  "messages": [
    {"role": "user", "content": "Hello!"}
  ],
  "temperature": 0.7,
  "max_tokens": 100
}
```

**Expected Response (OpenAI-compatible):**
```json
{
  "id": "chatcmpl-123",
  "object": "chat.completion",
  "created": 1677858242,
  "model": "phi-3-mini",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Hello! How can I help you?"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 20,
    "total_tokens": 30
  }
}
```

### 3. Streaming Chat Completion
```http
POST /v1/chat/completions
Content-Type: application/json

{
  "model": "phi-3-mini",
  "messages": [{"role": "user", "content": "Count to 3"}],
  "stream": true
}
```

**Expected Response (SSE format):**
```
data: {"id":"chatcmpl-123","choices":[{"index":0,"delta":{"content":"1"},"finish_reason":null}]}

data: {"id":"chatcmpl-123","choices":[{"index":0,"delta":{"content":"2"},"finish_reason":null}]}

data: {"id":"chatcmpl-123","choices":[{"index":0,"delta":{"content":"3"},"finish_reason":null}]}

data: {"id":"chatcmpl-123","choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}

data: [DONE]
```

### 4. Text Completion (Optional)
```http
POST /v1/completions
```

### 5. Embeddings (Optional)
```http
POST /v1/embeddings
```

## Configuration

### Foundry Local Connection

Edit `config.yaml`:

```yaml
foundry_local:
  api_url: http://localhost:8080  # Your Foundry Local endpoint
  timeout: 300                     # Request timeout (seconds)
  models_refresh_interval: 300     # Model cache refresh (seconds)
```

### Environment Variables

All config can be overridden with environment variables:

```bash
# Server config
export FOUNDRY_OLLAMA_SERVER__HOST=localhost
export FOUNDRY_OLLAMA_SERVER__PORT=11545

# Foundry Local config
export FOUNDRY_OLLAMA_FOUNDRY_LOCAL__API_URL=http://localhost:8080
export FOUNDRY_OLLAMA_FOUNDRY_LOCAL__TIMEOUT=300

# Logging
export FOUNDRY_OLLAMA_LOGGING__LEVEL=DEBUG
```

## Model Catalog

The server automatically syncs with Foundry Local's model catalog:

1. **On Startup**: Fetches and caches all available models
2. **Periodic Refresh**: Updates cache every `models_refresh_interval` seconds
3. **On Demand**: Validates model exists when receiving requests

### Model Validation

When a request comes in:
1. Check if model exists in cache
2. If not found, return 404 error with available models
3. If cache is stale, refresh in background

## Request Translation

### OpenAI → Foundry Local

The translator converts OpenAI API parameters to Foundry Local format:

| OpenAI Parameter | Foundry Local | Notes |
|-----------------|---------------|-------|
| `model` | `model` | Direct mapping |
| `messages` | `messages` | Direct mapping |
| `temperature` | `temperature` | Range: 0.0-2.0 |
| `max_tokens` | `max_tokens` | Max completion length |
| `top_p` | `top_p` | Nucleus sampling |
| `stream` | `stream` | Enable streaming |
| `stop` | `stop` | Stop sequences |
| `presence_penalty` | `presence_penalty` | -2.0 to 2.0 |
| `frequency_penalty` | `frequency_penalty` | -2.0 to 2.0 |

## Response Translation

### Foundry Local → OpenAI

If Foundry Local returns OpenAI-compatible responses, they're passed through directly.
Otherwise, implement custom conversion in `convert_*_response()` functions.

## Error Handling

### Connection Errors
```python
# Foundry Local not reachable
{
  "error": {
    "message": "Failed to connect to Foundry Local",
    "type": "connection_error",
    "code": "connection_error"
  }
}
```

### Model Not Found
```python
{
  "error": {
    "message": "Model 'unknown-model' not found. Available: ['phi-3-mini', 'llama-3']",
    "type": "invalid_request_error",
    "code": "model_not_found"
  }
}
```

### Timeout
```python
{
  "error": {
    "message": "Request timeout after 300s",
    "type": "timeout_error",
    "code": "timeout"
  }
}
```

## Streaming Implementation

The server supports Server-Sent Events (SSE) for streaming:

1. Client sends request with `stream: true`
2. Server opens streaming connection to Foundry Local
3. Server forwards chunks in OpenAI SSE format
4. Connection closes after `[DONE]` marker

Example streaming flow:
```python
async for chunk in client.chat_completion_stream(...):
    # Convert to OpenAI format
    openai_chunk = convert_chunk(chunk)
    # Send as SSE
    yield f"data: {json.dumps(openai_chunk)}\n\n"

yield "data: [DONE]\n\n"
```

## Performance Considerations

### Connection Pooling
- HTTP client maintains persistent connections
- Connection limits: 20 max, 10 keepalive

### Model Cache
- Reduces API calls to Foundry Local
- Configurable refresh interval
- Thread-safe with async locks

### Async Architecture
- FastAPI with uvicorn for async request handling
- Non-blocking I/O throughout
- Concurrent request support

## Customization Points

### Custom Response Conversion

If Foundry Local uses a different format, modify:

```python
# foundry_local_ollama/api/app.py

def convert_chat_completion_response(data: dict[str, Any]) -> ChatCompletionResponse:
    # Add your custom conversion logic here
    # Example: Handle Foundry Local specific format
    if "foundry_format" in data:
        return ChatCompletionResponse(
            id=data["request_id"],
            created=data["timestamp"],
            model=data["model_name"],
            # ... convert fields
        )
```

### Custom Request Translation

Modify the client methods:

```python
# foundry_local_ollama/foundry/client.py

async def chat_completion(self, model, messages, **kwargs):
    # Custom parameter mapping
    foundry_params = {
        "model_id": model,  # Different field name
        "prompt": messages,  # Different structure
        # ... custom mappings
    }
    
    response = await self._http_client.post(...)
```

### Adding New Endpoints

1. Add route in `api/app.py`
2. Add client method in `foundry/client.py`
3. Add data models in `models/openai.py`
4. Add conversion functions

## Debugging

### Enable Debug Logging

```yaml
# config.yaml
logging:
  level: DEBUG
```

Or:
```bash
export FOUNDRY_OLLAMA_LOGGING__LEVEL=DEBUG
```

### Check Foundry Local Connection

```bash
# Test if Foundry Local is reachable
curl http://localhost:8080/v1/models

# Test through our server
curl http://localhost:11545/v1/models
```

### View Logs

Logs include:
- Incoming requests
- Foundry Local API calls
- Response conversions
- Errors and exceptions

## Testing with Foundry Local

### Mock Server for Development

If you don't have Foundry Local running, you can use a mock server:

```python
# mock_foundry_local.py
from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/v1/models")
async def models():
    return {"models": [{"id": "phi-3-mini"}, {"id": "llama-3-8b"}]}

@app.post("/v1/chat/completions")
async def chat(request: dict):
    return {
        "id": "chatcmpl-test",
        "object": "chat.completion",
        "created": 1234567890,
        "model": request["model"],
        "choices": [{
            "index": 0,
            "message": {"role": "assistant", "content": "Mock response"},
            "finish_reason": "stop"
        }],
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}
    }

if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8080)
```

Run the mock server:
```bash
python mock_foundry_local.py
```

Then test your Ollama server against it.

## Troubleshooting

See [QUICKSTART.md](QUICKSTART.md) for common issues and solutions.
