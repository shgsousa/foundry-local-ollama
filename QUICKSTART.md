# Foundry Local Ollama

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -e .
   ```

2. **Create configuration:**
   ```bash
   cp config.yaml.example config.yaml
   # Edit config.yaml and set your Foundry Local API URL
   ```

3. **Start the server:**
   ```bash
   python main.py
   ```

4. **Test the server:**
   ```bash
   # In another terminal
   python examples/simple_test.py
   ```

## Configuration

The server can be configured via:
1. `config.yaml` file (recommended)
2. Environment variables with `FOUNDRY_OLLAMA_` prefix

Example environment variables:
```bash
export FOUNDRY_OLLAMA_SERVER__HOST=0.0.0.0
export FOUNDRY_OLLAMA_SERVER__PORT=11545
export FOUNDRY_OLLAMA_FOUNDRY_LOCAL__API_URL=http://localhost:8080
```

## Foundry Local Setup

Before running this server, you need to have Microsoft Foundry Local running.
Please refer to [foundrylocal.ai](https://www.foundrylocal.ai/) for installation instructions.

Typical Foundry Local endpoint: `http://localhost:8080`

## API Compatibility

This server provides an OpenAI-compatible API, so you can use any OpenAI client library:

### Python (OpenAI SDK)
```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11545/v1",
    api_key="not-needed"
)

response = client.chat.completions.create(
    model="phi-3-mini",
    messages=[{"role": "user", "content": "Hello!"}]
)
```

### cURL
```bash
curl http://localhost:11545/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "phi-3-mini",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

## Troubleshooting

### Server won't start
- Check if port 11545 is already in use
- Verify Python version is 3.12+
- Ensure all dependencies are installed

### No models available
- Verify Foundry Local is running
- Check the `api_url` in config.yaml
- Check logs for connection errors

### Model not found error
- List available models: `curl http://localhost:11545/v1/models`
- Use a model ID from the list
- Wait for model cache to refresh (default: 5 minutes)

## Development

### Install development dependencies
```bash
pip install -e ".[dev]"
```

### Run tests
```bash
pytest
```

### Code formatting
```bash
black foundry_local_ollama
ruff check foundry_local_ollama
```

### Type checking
```bash
mypy foundry_local_ollama
```

## Architecture Notes

The system consists of:

1. **FastAPI Server**: Handles HTTP requests on port 11545
2. **FoundryLocalClient**: Communicates with Foundry Local API
3. **Model Caching**: Caches model list to reduce API calls
4. **Request Translation**: Converts OpenAI format to Foundry Local format
5. **Response Translation**: Converts Foundry Local responses back to OpenAI format

## Limitations

- Only supports models available in Foundry Local catalog
- Response format conversion assumes Foundry Local uses similar formats to OpenAI
- Some advanced OpenAI features may not be supported

## Contributing

Contributions are welcome! Please ensure:
- Code is formatted with Black
- Type hints are added
- Tests pass
- Documentation is updated
