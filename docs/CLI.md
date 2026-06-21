# flollama CLI Guide

The `flollama` CLI is an Ollama-compatible command-line interface for Foundry Local Ollama.

## Installation

After installing the package, the `flollama` command will be available:

```bash
pip install -e .
```

Or use the standalone script:

```bash
python flollama.py --help
```

## Usage

```
flollama [command] [options]
```

## Available Commands

### serve - Start the Server

Start the Foundry Local Ollama server.

```bash
# Start server on default port (11545)
flollama serve

# Start on custom host/port
flollama serve --host 0.0.0.0 --port 8080
```

**Options:**
- `--host` - Host to bind to (default: localhost)
- `--port` - Port to bind to (default: 11545)

---

### run - Chat with a Model

Run a model for chat, either with a single prompt or in interactive mode.

```bash
# Interactive mode
flollama run phi-3-mini

# Single prompt
flollama run phi-3-mini "What is the capital of France?"

# With options
flollama run phi-3-mini "Tell me a joke" --verbose
```

**Arguments:**
- `MODEL` - Model name (required)
- `PROMPT` - Optional prompt for single-shot mode

**Options:**
- `--format` - Response format (e.g., json)
- `--keepalive` - Duration to keep model loaded
- `--verbose` - Show timing information
- `--nowordwrap` - Don't wrap text

**Interactive Mode Commands:**
- `/bye`, `/exit`, `/quit` - Exit the chat
- `/clear` - Clear conversation history
- `/help` - Show help

**Example Interactive Session:**

```
$ flollama run phi-3-mini

╭────────────────────────────────────────╮
│ Chat with phi-3-mini                   │
│ Type your message and press Enter.     │
│ Use /bye to exit.                      │
╰────────────────────────────────────────╯

>>> Hello! How are you?

I'm doing well, thank you! How can I help you today?

>>> Tell me a joke

Why don't scientists trust atoms?
Because they make up everything!

>>> /bye
Goodbye!
```

---

### list / ls - List Models

List all available models from Foundry Local.

```bash
flollama list
# or
flollama ls
```

**Example Output:**

```
                    Available Models                     
┏━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━┳━━━━━━━━━━━━━━━━━━━━┓
┃ NAME          ┃ ID            ┃ SIZE ┃ MODIFIED           ┃
┡━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━╇━━━━━━━━━━━━━━━━━━━━┩
│ phi-3-mini    │ phi-3-mini    │ N/A  │ 2024-06-06 18:30:00│
│ llama-3-8b    │ llama-3-8b    │ N/A  │ 2024-06-06 18:30:00│
│ mistral-7b    │ mistral-7b    │ N/A  │ 2024-06-06 18:30:00│
└───────────────┴───────────────┴──────┴────────────────────┘
```

---

### ps - List Running Models

List currently running models.

```bash
flollama ps
```

**Note:** Foundry Local Ollama is stateless, so models are loaded on-demand and automatically unloaded.

---

### show - Show Model Information

Show detailed information about a model.

```bash
# Basic info
flollama show phi-3-mini

# With details
flollama show phi-3-mini --verbose
flollama show phi-3-mini --parameters
flollama show phi-3-mini --license
```

**Options:**
- `--license` - Show model license
- `--modelfile` - Show Modelfile
- `--parameters` - Show parameters
- `--system` - Show system message
- `--template` - Show template
- `-v, --verbose` - Show detailed information

---

### pull - Pull a Model

Informational command about pulling models.

```bash
flollama pull phi-3-mini
```

**Note:** Models are managed by Foundry Local. This command provides information only.

---

### Other Commands

The following Ollama commands are informational or not supported:

- `push` - Not supported (models managed by Foundry Local)
- `create` - Not supported (models managed by Foundry Local)
- `rm` - Not supported (models managed by Foundry Local)
- `cp` - Not supported (models managed by Foundry Local)
- `stop` - Informational (models auto-unload)

---

## Environment Variables

### OLLAMA_HOST

Set the server address (default: `127.0.0.1:11545`)

```bash
export OLLAMA_HOST=http://localhost:11545
flollama list
```

### OLLAMA_EDITOR

Set the editor for interactive prompt editing (Ctrl+G)

```bash
export OLLAMA_EDITOR=vim
```

### OLLAMA_NOHISTORY

Disable readline history

```bash
export OLLAMA_NOHISTORY=1
```

---

## Complete Examples

### Start Server and Chat

```bash
# Terminal 1: Start server
flollama serve

# Terminal 2: Chat with a model
flollama run phi-3-mini
```

### Quick Question

```bash
flollama run phi-3-mini "What is Python?"
```

### JSON Output

```bash
flollama run phi-3-mini "List 3 colors in JSON" --format json
```

### Check Available Models

```bash
flollama list
```

### Get Model Details

```bash
flollama show phi-3-mini --verbose
```

---

## Differences from Ollama

### Supported

✅ `serve` - Start server  
✅ `run` - Interactive chat  
✅ `list`/`ls` - List models  
✅ `ps` - List running models (informational)  
✅ `show` - Model information  

### Informational Only

ℹ️ `pull` - Shows information about Foundry Local  
ℹ️ `stop` - Explains auto-unloading behavior  

### Not Supported

❌ `push` - Models managed by Foundry Local  
❌ `create` - Models managed by Foundry Local  
❌ `rm` - Models managed by Foundry Local  
❌ `cp` - Models managed by Foundry Local  

---

## Troubleshooting

### Command not found: flollama

Make sure you've installed the package:

```bash
pip install -e .
```

Or use the standalone script:

```bash
python flollama.py --help
```

### Cannot connect to server

Start the server first:

```bash
flollama serve
```

Or check if it's running on a different port:

```bash
export OLLAMA_HOST=http://localhost:8080
flollama list
```

### Model not found

List available models:

```bash
flollama list
```

Make sure Foundry Local is running and has models available.

### Server won't start

Check if the port is already in use:

```bash
lsof -i :11545  # Check what's using the port
```

Use a different port:

```bash
flollama serve --port 8080
```

---

## Tips & Tricks

### Use Aliases

```bash
# Add to ~/.bashrc or ~/.zshrc
alias fl='flollama'
alias flr='flollama run'
alias fll='flollama list'

# Then use:
fl list
flr phi-3-mini "Hello!"
```

### Quick Chat

Create a shell function for quick chats:

```bash
# Add to ~/.bashrc or ~/.zshrc
chat() {
    flollama run phi-3-mini "$*"
}

# Use:
chat "What is AI?"
```

### Verbose Mode

Always show timings:

```bash
# Add to ~/.bashrc or ~/.zshrc
export FLOLLAMA_VERBOSE=1
```

### Check Server Status

```bash
# Quick check if server is running
curl http://localhost:11545/health
```

---

## Integration with Other Tools

### Use with jq

```bash
flollama run phi-3-mini "List 3 fruits in JSON" --format json | jq
```

### Pipe Input

```bash
echo "Explain this: $(cat file.txt)" | flollama run phi-3-mini
```

### Script Usage

```bash
#!/bin/bash

# Get response from model
response=$(flollama run phi-3-mini "What is 2+2?")
echo "Model says: $response"
```

---

## Advanced Usage

### Custom Server Location

```bash
# Point to a different server
export OLLAMA_HOST=http://192.168.1.100:11545
flollama list
```

### Multiple Servers

```bash
# Production server
OLLAMA_HOST=http://prod:11545 flollama run phi-3-mini "Hello"

# Development server
OLLAMA_HOST=http://localhost:11545 flollama run phi-3-mini "Hello"
```

### Automation

```bash
# Test all models
for model in $(flollama list | tail -n +4 | awk '{print $1}'); do
    echo "Testing $model..."
    flollama run "$model" "Say hello" --verbose
done
```

---

## Getting Help

```bash
# General help
flollama --help

# Command-specific help
flollama run --help
flollama serve --help
flollama list --help

# Show version
flollama --version
```
