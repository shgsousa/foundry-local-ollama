# Project Structure

```
foundry-local-ollama/
├── foundry_local_ollama/          # Main package
│   ├── __init__.py               # Package initialization
│   ├── __main__.py               # CLI entry point
│   ├── config.py                 # Configuration management
│   │
│   ├── api/                      # FastAPI application
│   │   ├── __init__.py
│   │   └── app.py               # API routes & handlers
│   │
│   ├── foundry/                  # Foundry Local integration
│   │   ├── __init__.py
│   │   └── client.py            # Foundry Local HTTP client
│   │
│   ├── models/                   # Data models
│   │   ├── __init__.py
│   │   └── openai.py            # OpenAI-compatible models
│   │
│   └── utils/                    # Utility functions
│       ├── __init__.py
│       └── formatting.py         # Response formatting
│
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── conftest.py              # Test configuration
│   └── test_client.py           # Client tests
│
├── examples/                     # Example scripts
│   ├── mock_foundry_local.py   # Mock server for testing
│   ├── simple_test.py          # Simple test script
│   └── test_client.py          # Full client test
│
├── docs/                         # Documentation
│   └── INTEGRATION.md           # Integration guide
│
├── main.py                       # Entry point script
├── pyproject.toml               # Project configuration
├── config.yaml.example          # Example configuration
├── setup.sh                     # Setup script
├── Dockerfile                   # Docker configuration
├── .gitignore                   # Git ignore rules
├── README.md                    # Main documentation
└── QUICKSTART.md                # Quick start guide
```

## Key Components

### 1. Configuration (`config.py`)
- YAML-based configuration
- Environment variable overrides
- Pydantic models for validation

### 2. API Layer (`api/app.py`)
- FastAPI endpoints
- OpenAI-compatible routes
- Streaming support
- Error handling

### 3. Foundry Client (`foundry/client.py`)
- HTTP client for Foundry Local
- Model catalog caching
- Request/response handling
- Streaming support

### 4. Data Models (`models/openai.py`)
- OpenAI-compatible request/response models
- Pydantic validation
- Type hints

### 5. Utilities (`utils/`)
- Helper functions
- Response formatting

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root/status endpoint |
| `/health` | GET | Health check |
| `/v1/models` | GET | List available models |
| `/v1/chat/completions` | POST | Chat completions |
| `/v1/completions` | POST | Text completions |
| `/v1/embeddings` | POST | Generate embeddings |

## Data Flow

### Non-Streaming Request
```
Client Request
    ↓
FastAPI Endpoint
    ↓
Request Validation (Pydantic)
    ↓
Model Validation (Check cache)
    ↓
Foundry Local Client
    ↓
HTTP Request to Foundry Local
    ↓
Response Conversion
    ↓
FastAPI Response
    ↓
Client Response
```

### Streaming Request
```
Client Request (stream=true)
    ↓
FastAPI Endpoint
    ↓
Request Validation
    ↓
Foundry Local Client
    ↓
HTTP Streaming Request
    ↓
SSE Stream Processing
    │
    ├─→ Chunk Received
    │   ↓
    │   Convert to OpenAI Format
    │   ↓
    │   Yield SSE Event
    │   ↓
    └─→ Loop until [DONE]
    ↓
Close Stream
```

## Configuration Flow

```
1. Check for config.yaml in current directory
    ↓ (not found)
2. Check for config.yml in current directory
    ↓ (not found)
3. Check ~/.foundry-local-ollama/config.yaml
    ↓ (not found)
4. Use default configuration
    ↓
5. Override with environment variables
    ↓
6. Final configuration loaded
```

## Model Catalog Caching

```
Server Start
    ↓
Fetch Models from Foundry Local
    ↓
Store in Cache (with timestamp)
    ↓
Serve Requests from Cache
    ↓
Background Refresh (every N seconds)
    ↓
Update Cache
```

## Error Handling

```
Request Received
    ↓
Try: Process Request
    ├─→ Success → Return Response
    │
    └─→ Exception Caught
        ├─→ HTTPException → Return structured error
        ├─→ Connection Error → Return 503 error
        ├─→ Timeout → Return timeout error
        └─→ Other → Return 500 error
```

## Testing Strategy

### Unit Tests
- Configuration loading
- Model parsing
- Request/response conversion
- Client initialization

### Integration Tests
- API endpoint testing
- Foundry Local communication
- Streaming functionality
- Error scenarios

### Mock Server
- Simulate Foundry Local responses
- Test without real Foundry Local
- Development and CI/CD

## Deployment Options

### Local Development
```bash
python main.py
```

### Production (with Uvicorn)
```bash
uvicorn foundry_local_ollama.api.app:create_app --host 0.0.0.0 --port 11545
```

### Docker
```bash
docker build -t foundry-local-ollama .
docker run -p 11545:11545 foundry-local-ollama
```

### Systemd Service
```ini
[Unit]
Description=Foundry Local Ollama API
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/foundry-local-ollama
ExecStart=/path/to/.venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## Performance Considerations

### Connection Pooling
- Max connections: 20
- Keepalive connections: 10
- Automatic reconnection

### Caching
- Model list cached for 5 minutes (configurable)
- Thread-safe async locks
- Graceful fallback on cache miss

### Async Operations
- Non-blocking I/O
- Concurrent request handling
- Efficient streaming

## Security Considerations

### Authentication
- Currently: No authentication (local use)
- Production: Add API key validation
- Network: Bind to localhost by default

### Input Validation
- Pydantic models validate all inputs
- Parameter range checking
- SQL injection prevention (no SQL)

### Error Information
- Production: Limit error details
- Development: Full stack traces
- Logging: Separate from responses

## Monitoring & Observability

### Logging
- Structured logging
- Configurable log levels
- Request/response logging

### Metrics (Future)
- Request count
- Response times
- Error rates
- Model usage

### Health Checks
- `/health` endpoint
- Foundry Local connectivity check
- Model availability check

## Extensibility

### Adding New Endpoints
1. Add route in `api/app.py`
2. Add client method in `foundry/client.py`
3. Add models in `models/openai.py`
4. Add tests

### Custom Response Formats
1. Modify conversion functions in `api/app.py`
2. Add custom parsers
3. Update tests

### Plugin System (Future)
- Middleware support
- Custom authenticators
- Response transformers
- Request validators
