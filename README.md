# Foundry Local Ollama

An OpenAI-compatible API server that uses Microsoft Foundry Local as the backend, providing an Ollama-like experience on localhost:11545.

## Features

- 🔌 OpenAI-compatible API endpoints
- 🚀 FastAPI-based async server
- 📦 Model catalog synced from Foundry Local
- 🔄 Streaming support for chat completions
- 🎯 Only uses models from Foundry Local catalog
- 💻 **Ollama-compatible CLI (`flollama`)**
- ⚡ **Auto-detection and start of Microsoft Foundry Local**

## Supported Endpoints

- `POST /v1/chat/completions` - Chat completions (with streaming)
- `POST /v1/completions` - Text completions
- `GET /v1/models` - List available models
- `POST /v1/embeddings` - Generate embeddings (if supported)

## Installation

```bash
# Install dependencies
pip install -e .
```

## Configuration

**Quick Start (Recommended):**

Just use auto-detection - no configuration needed!

```bash
flollama serve --auto-start-foundry
```

**Manual Configuration:**

Create a `config.yaml` file:

```yaml
server:
  host: localhost
  port: 11545

foundry_local:
  api_url: http://localhost:11454  # Auto-detected if using --auto-start-foundry
  timeout: 300
  models_refresh_interval: 300
  
logging:
  level: INFO
```

## Usage

### Quick Start (Easiest) ⚡

```bash
# Start server with auto-detection and auto-start of Foundry
flollama serve --auto-start-foundry

# In another terminal, use it!
flollama list
flollama run phi-3-mini
```

### Server Mode

```bash
# Start the server (traditional way)
python main.py

# Or use the CLI
flollama serve

# Or with Foundry auto-start
flollama serve --auto-start-foundry
```

### CLI Mode (Ollama-compatible)

```bash
# Interactive chat
flollama run phi-3-mini

# Single prompt
flollama run phi-3-mini "What is the capital of France?"

# List models
flollama list

# Show model info
flollama show phi-3-mini
```

See [CLI Documentation](docs/CLI.md) for complete CLI guide.

## Testing with OpenAI SDK

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11545/v1",
    api_key="not-needed"  # Foundry Local doesn't require API key
)

# List models
models = client.models.list()
print(models)

# Chat completion
response = client.chat.completions.create(
    model="phi-3-mini",  # Use a model from Foundry Local catalog
    messages=[
        {"role": "user", "content": "Hello!"}
    ]
)
print(response.choices[0].message.content)
```

## Testing with flollama CLI

```bash
# Start server
flollama serve

# In another terminal:
# List available models
flollama list

# Chat interactively
flollama run phi-3-mini

# Single question
flollama run phi-3-mini "What is Python?"

# Show model info
flollama show phi-3-mini
```

## Architecture

```
┌─────────────────┐
│  OpenAI Client  │
└────────┬────────┘
         │ HTTP (OpenAI format)
         ▼
┌─────────────────────────────┐
│   FastAPI Server :11545     │
│  ┌─────────────────────┐   │
│  │ OpenAI API Endpoints│   │
│  └──────────┬──────────┘   │
│             ▼              │
│  ┌─────────────────────┐   │
│  │ Request Translator  │   │
│  └──────────┬──────────┘   │
│             ▼              │
│  ┌─────────────────────┐   │
│  │ Foundry Local Client│   │
│  └──────────┬──────────┘   │
└─────────────┼──────────────┘
              │ HTTP (Foundry Local format)
              ▼
┌─────────────────────────────┐
│   Microsoft Foundry Local   │
│   (Model Backend)           │
└─────────────────────────────┘
```
