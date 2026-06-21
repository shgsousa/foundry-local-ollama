# flollama Quick Reference

## Installation

```bash
pip install -e .
```

## Commands

| Command | Description | Example |
|---------|-------------|---------|
| `serve` | Start server | `flollama serve` |
| `run` | Chat with model | `flollama run phi-3-mini` |
| `list`/`ls` | List models | `flollama list` |
| `ps` | Running models | `flollama ps` |
| `show` | Model info | `flollama show phi-3-mini` |
| `pull` | Info about pulling | `flollama pull phi-3-mini` |

## Quick Examples

```bash
# Start server
flollama serve

# Interactive chat
flollama run phi-3-mini

# Single question
flollama run phi-3-mini "What is AI?"

# List models
flollama list

# Model details
flollama show phi-3-mini --verbose
```

## Interactive Chat Commands

| Command | Action |
|---------|--------|
| `/bye`, `/exit`, `/quit` | Exit chat |
| `/clear` | Clear conversation |
| `/help` | Show help |

## Environment Variables

```bash
export OLLAMA_HOST=http://localhost:11545  # Server address
export OLLAMA_EDITOR=vim                   # Editor for Ctrl+G
export OLLAMA_NOHISTORY=1                  # Disable history
```

## Common Options

```bash
--verbose      # Show timings
--nowordwrap   # Don't wrap text
--format json  # Response format
```

## Server Ports

- Default: `localhost:11545`
- Custom: `flollama serve --port 8080`
- Change: `export OLLAMA_HOST=http://localhost:8080`

## Troubleshooting

```bash
# Check server
curl http://localhost:11545/health

# Check models
flollama list

# Check logs
flollama serve --verbose

# Different port
flollama serve --port 8080
```

## Integration

### With OpenAI SDK

```python
from openai import OpenAI
client = OpenAI(base_url="http://localhost:11545/v1", api_key="x")
```

### With LangChain

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(base_url="http://localhost:11545/v1", api_key="x")
```

### With curl

```bash
curl http://localhost:11545/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"phi-3-mini","messages":[{"role":"user","content":"Hi"}]}'
```

## Aliases

```bash
# Add to ~/.bashrc or ~/.zshrc
alias fl='flollama'
alias flr='flollama run'
alias fll='flollama list'
alias fls='flollama serve'
```

## Tips

- Use `Tab` for command completion (if shell configured)
- Press `Ctrl+C` in chat to cancel (not exit)
- Use `/clear` to start fresh conversation
- Add `--verbose` to see response times
- Models load on-demand (no need to pull)

---

**Full Documentation:** [docs/CLI.md](CLI.md)
