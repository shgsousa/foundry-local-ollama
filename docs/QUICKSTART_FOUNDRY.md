# Quick Start with Foundry Integration

## Prerequisites

1. **Microsoft Foundry Local** must be installed
2. **Python 3.12+** 
3. **foundry-local-ollama** package

## Installation

```powershell
# Install the package
pip install -e .
```

## Option 1: Automatic (Recommended) ⚡

Let flollama automatically detect and start Foundry:

```powershell
# Start flollama server (will auto-detect/start Foundry)
flollama serve --auto-start-foundry
```

That's it! The server will:
1. Check if Foundry is running
2. Start Foundry if needed
3. Detect the correct URL automatically
4. Start the flollama server

Then in another terminal:

```powershell
# Use it!
flollama list
flollama run phi-3-mini
```

## Option 2: Manual

Start services separately:

```powershell
# Terminal 1: Start Foundry
foundry server start

# Terminal 2: Start flollama
flollama serve

# Terminal 3: Use it
flollama list
flollama run phi-3-mini
```

## Option 3: Testing Without Foundry

Use the mock server for testing:

```powershell
# Terminal 1: Start mock Foundry
python examples/mock_foundry_local.py

# Terminal 2: Start flollama
flollama serve

# Terminal 3: Test it
flollama run phi-3-mini
```

## Verify Installation

```powershell
# Test Foundry integration
python examples/test_foundry_integration.py
```

This will:
- Find the Foundry executable
- Check if Foundry is running
- Offer to start it if needed

## Check Status

### Check Foundry
```powershell
foundry server status
```

Expected output:
```
State    Ready
Web URLs http://127.0.0.1:11454
```

### Check flollama
```powershell
curl http://localhost:11545/health
```

Expected output:
```json
{"status":"healthy"}
```

## Common Commands

```powershell
# Start everything (auto mode)
flollama serve --auto-start-foundry

# List models
flollama list

# Interactive chat
flollama run phi-3-mini

# Single question
flollama run phi-3-mini "What is Python?"

# Show model info
flollama show phi-3-mini

# Check Foundry status
foundry server status

# Stop Foundry
foundry server stop
```

## Troubleshooting

### "Foundry executable not found"

**Check if installed:**
```powershell
where foundry
```

**Should show:**
```
C:\Users\<USERNAME>\AppData\Local\Microsoft\WindowsApps\foundry.exe
```

If not found, install Foundry from Microsoft.

### "flollama server is not running"

**Start it:**
```powershell
flollama serve --auto-start-foundry
```

### "Could not start Foundry"

**Start manually:**
```powershell
foundry server start
```

**Check logs:**
```powershell
foundry server logs
```

### "Connection refused"

**Check both services:**
```powershell
# Check Foundry
foundry server status

# Check flollama
curl http://localhost:11545/health
```

## Configuration

Default ports:
- **Foundry Local**: 11454
- **flollama server**: 11545

### Custom Configuration

Create `config.yaml`:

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

## What's Different?

### Old Way (Before Integration)
```powershell
# Had to know the exact Foundry URL
# Had to start Foundry separately
# Had to configure the URL in config.yaml
flollama serve
```

### New Way (With Integration) ✨
```powershell
# Just run this - everything is automatic!
flollama serve --auto-start-foundry
```

The CLI now:
- ✓ Finds Foundry executable automatically
- ✓ Checks if Foundry is running
- ✓ Starts Foundry if needed
- ✓ Detects the correct URL
- ✓ Provides helpful error messages

## Next Steps

1. **Test the integration**:
   ```powershell
   python examples/test_foundry_integration.py
   ```

2. **Start using it**:
   ```powershell
   flollama serve --auto-start-foundry
   flollama run phi-3-mini
   ```

3. **Read more**:
   - [Foundry Integration Guide](FOUNDRY_INTEGRATION.md)
   - [CLI Documentation](CLI.md)
   - [Complete Guide](../IMPLEMENTATION_SUMMARY.md)

## Quick Test

Run this complete test:

```powershell
# 1. Test Foundry integration
python examples/test_foundry_integration.py

# 2. Start server with auto-detection
flollama serve --auto-start-foundry

# 3. In another terminal, test it
flollama list
flollama run phi-3-mini "Hello!"
```

That's it! You're ready to use flollama with Microsoft Foundry Local! 🚀
