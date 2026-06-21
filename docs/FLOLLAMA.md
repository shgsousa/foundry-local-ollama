# flollama - Foundry Local Ollama CLI

**An Ollama-compatible CLI for Microsoft Foundry Local**

## What is flollama?

`flollama` is a command-line interface that mimics the Ollama CLI but uses Microsoft Foundry Local as the backend. It provides a familiar, Ollama-like experience while leveraging your local Foundry Local models.

## Why flollama?

- ✅ **Familiar Interface** - Same commands as Ollama
- ✅ **Local Control** - Uses Foundry Local (no cloud needed)
- ✅ **Compatible** - Works with Foundry Local models
- ✅ **Feature-Rich** - Interactive chat, streaming, model management
- ✅ **Fast** - Async architecture, efficient caching

## Installation

```bash
# Clone/download the project
cd foundry-local-ollama

# Install
pip install -e .

# Verify
flollama --version
```

## Quick Start

```bash
# 1. Start the server
flollama serve

# 2. In another terminal, list models
flollama list

# 3. Chat with a model
flollama run phi-3-mini
```

## Common Commands

### Start Server
```bash
flollama serve                    # Default: localhost:11545
flollama serve --port 8080        # Custom port
flollama serve --host 0.0.0.0     # Bind to all interfaces
```

### Chat with Models
```bash
# Interactive mode
flollama run phi-3-mini

# Single prompt
flollama run phi-3-mini "What is AI?"

# With verbose output
flollama run phi-3-mini "Explain Python" --verbose
```

### List Models
```bash
flollama list      # or 'ls'
```

### Show Model Info
```bash
flollama show phi-3-mini
flollama show phi-3-mini --verbose
```

### Check Running Models
```bash
flollama ps
```

## Interactive Chat

```bash
$ flollama run phi-3-mini

╭────────────────────────────────╮
│ Chat with phi-3-mini           │
│ Type /bye to exit.             │
╰────────────────────────────────╯

>>> Hello! How are you?

I'm doing well, thank you! How can I help you today?

>>> Tell me about Python

Python is a high-level programming language...

>>> /clear
Conversation cleared

>>> /bye
Goodbye!
```

### Interactive Commands

- `/bye`, `/exit`, `/quit` - Exit chat
- `/clear` - Clear conversation history
- `/help` - Show help

## Environment Variables

```bash
# Set server address
export OLLAMA_HOST=http://localhost:11545

# Use custom editor
export OLLAMA_EDITOR=vim

# Disable history
export OLLAMA_NOHISTORY=1
```

## Comparison with Ollama

### ✅ Supported Commands

| Command | Description | Notes |
|---------|-------------|-------|
| `serve` | Start server | Full support |
| `run` | Chat with model | Full support |
| `list`/`ls` | List models | Full support |
| `ps` | Running models | Shows info message |
| `show` | Model info | Full support |

### ℹ️ Informational Commands

| Command | Description | Notes |
|---------|-------------|-------|
| `pull` | Pull model | Shows Foundry Local info |
| `stop` | Stop model | Shows auto-unload info |

### ❌ Unsupported Commands

These commands don't apply because models are managed by Foundry Local:

- `push` - Models can't be pushed
- `create` - Models can't be created
- `rm` - Models can't be removed
- `cp` - Models can't be copied

## Examples

### Quick Question
```bash
flollama run phi-3-mini "What is 2+2?"
```

### Interactive Session
```bash
flollama run phi-3-mini
```

### Show Timing
```bash
flollama run phi-3-mini "Count to 10" --verbose
```

### List All Models
```bash
flollama list
```

### Model Details
```bash
flollama show phi-3-mini --verbose
```

## Integration

### Shell Aliases
```bash
# Add to ~/.bashrc or ~/.zshrc
alias fl='flollama'
alias flr='flollama run'
alias fll='flollama list'
alias fls='flollama serve'

# Use:
fl list
flr phi-3-mini "Hello"
```

### Scripts
```bash
#!/bin/bash
# chat.sh - Quick chat script

model="phi-3-mini"
prompt="$*"

if [ -z "$prompt" ]; then
    flollama run "$model"
else
    flollama run "$model" "$prompt"
fi
```

### With Other Tools
```bash
# Pipe input
cat file.txt | flollama run phi-3-mini "Summarize this:"

# JSON output
flollama run phi-3-mini "List 3 colors in JSON" --format json | jq

# In scripts
response=$(flollama run phi-3-mini "What is AI?" 2>/dev/null)
echo "AI is: $response"
```

## Configuration

### Default Settings

- **Server**: `localhost:11545`
- **Config file**: `config.yaml`
- **Environment**: `OLLAMA_HOST`

### Custom Server
```bash
# Different port
export OLLAMA_HOST=http://localhost:8080
flollama list

# Different host
export OLLAMA_HOST=http://192.168.1.100:11545
flollama run phi-3-mini
```

## Troubleshooting

### Command not found
```bash
# Install package
pip install -e .

# Or use standalone
python flollama.py --help
```

### Cannot connect
```bash
# Start server
flollama serve

# Check server
curl http://localhost:11545/health
```

### No models
```bash
# Check Foundry Local is running
# Check config.yaml points to correct URL
# Check logs: flollama serve --verbose
```

## Advanced Usage

### Multiple Models
```bash
# Chat with different models
flollama run phi-3-mini
flollama run llama-3-8b
flollama run mistral-7b
```

### Automation
```bash
# Test all models
for model in $(flollama list | tail -n +4 | awk '{print $1}'); do
    echo "Testing $model..."
    flollama run "$model" "Hello" --verbose
done
```

### Custom Server Setup
```bash
# Production server
flollama serve --host 0.0.0.0 --port 80

# Development
flollama serve --port 8080

# Multiple instances
flollama serve --port 11545 &
flollama serve --port 11546 &
```

## Documentation

- **Full CLI Guide**: [docs/CLI.md](../docs/CLI.md)
- **Quick Reference**: [docs/CLI_QUICKREF.md](../docs/CLI_QUICKREF.md)
- **Architecture**: [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md)
- **Integration**: [docs/INTEGRATION.md](../docs/INTEGRATION.md)

## Getting Help

```bash
# General help
flollama --help

# Command help
flollama run --help
flollama serve --help
flollama list --help

# Version
flollama --version
```

## Tips

1. **Use aliases** - Make common commands shorter
2. **Set OLLAMA_HOST** - Avoid specifying server each time
3. **Use --verbose** - See response times and debug info
4. **Try /clear** - Start fresh conversation without restarting
5. **Check /help** - See available commands in interactive mode

## Next Steps

1. **Install**: `pip install -e .`
2. **Start**: `flollama serve`
3. **Chat**: `flollama run phi-3-mini`
4. **Explore**: Try different commands and models
5. **Integrate**: Use in your scripts and workflows

---

**Enjoy using flollama!** 🚀

For issues or questions, see the main documentation at [IMPLEMENTATION_SUMMARY.md](../IMPLEMENTATION_SUMMARY.md)
