# Foundry Integration Guide

## Foundry Executable Location

The flollama CLI now automatically detects and integrates with Microsoft Foundry Local.

### Default Location (Windows)
```
C:\Users\<USERNAME>\AppData\Local\Microsoft\WindowsApps\foundry.exe
```

### Checking Foundry Status

```powershell
# Check if Foundry is running
foundry server status

# Expected output:
# State    Ready
# PID      <process_id>
# Started  <timestamp>
# Web URLs http://127.0.0.1:11454
```

## Auto-Starting Foundry

The flollama CLI can now automatically start Foundry Local if it's not running.

### Option 1: Auto-start when starting server

```bash
flollama serve --auto-start-foundry
```

This will:
1. Check if Foundry is running
2. If not, start it automatically
3. Use the Foundry URL in the configuration

### Option 2: Auto-start when using CLI commands

The CLI will automatically detect Foundry status and offer to start it:

```bash
flollama list
```

If Foundry isn't running, you'll see:
```
Warning: flollama server is not running
✓ Foundry Local is running at: http://127.0.0.1:11454

To start the flollama server, run:
  flollama serve
```

Or if Foundry isn't running either:
```
Warning: flollama server is not running
Attempting to start Foundry Local...
✓ Foundry Local started at: http://127.0.0.1:11454
```

## Manual Foundry Management

### Start Foundry
```bash
foundry server start
```

### Stop Foundry
```bash
foundry server stop
```

### Restart Foundry
```bash
foundry server restart
```

### Check Status
```bash
foundry server status
```

### View Logs
```bash
foundry server logs
```

## Configuration

The default Foundry Local URL is now **http://localhost:11454** (updated from 8080).

### config.yaml
```yaml
foundry_local:
  api_url: http://localhost:11454  # Foundry's default port
  timeout: 300
  models_refresh_interval: 300
```

The flollama server will automatically detect the correct Foundry URL when you start it with `--auto-start-foundry`.

## Troubleshooting

### Foundry executable not found

If you see:
```
Foundry executable not found
Searched locations:
  - C:\Users\<USERNAME>\AppData\Local\Microsoft\WindowsApps\foundry.exe
```

**Solution:**
1. Make sure Foundry is installed
2. Check if it's in your PATH: `where foundry`
3. If it's in a different location, the CLI will try to find it

### Foundry won't start

If auto-start fails:
```
Could not start Foundry Local
```

**Solution:**
1. Start Foundry manually:
   ```bash
   foundry server start
   ```
2. Check for errors:
   ```bash
   foundry server logs
   ```
3. Verify it's running:
   ```bash
   foundry server status
   ```

### Wrong port

If Foundry is running on a different port:

**Solution:**
1. Check the actual port:
   ```bash
   foundry server status
   ```
   Look for the "Web URLs" line

2. Update your config.yaml:
   ```yaml
   foundry_local:
     api_url: http://localhost:<YOUR_PORT>
   ```

## Complete Workflow

### First Time Setup

```powershell
# 1. Install flollama
pip install -e .

# 2. Start Foundry (if not already running)
foundry server start

# 3. Start flollama server (with auto-detection)
flollama serve --auto-start-foundry

# 4. In another terminal, use it!
flollama list
flollama run phi-3-mini
```

### Daily Use

```powershell
# Just start the server (it will detect Foundry)
flollama serve

# Or let it auto-start Foundry
flollama serve --auto-start-foundry
```

## Integration Details

### How it works

1. **Detection**: flollama uses `foundry server status` to detect if Foundry is running
2. **Auto-start**: If enabled, flollama runs `foundry server start`
3. **URL Discovery**: flollama automatically uses the URL from Foundry's status
4. **Configuration**: The detected URL overrides the config file setting

### Commands Used

The CLI uses these Foundry commands:
- `foundry server status -o json` - Check status (JSON output)
- `foundry server status` - Check status (text output)
- `foundry server start [--port <port>]` - Start server

### Status Detection

The CLI considers Foundry running if:
- `foundry server status` returns a "Ready" or "Running" state
- The Web URLs field contains a valid HTTP URL

## Advanced Usage

### Custom Port for Foundry

```bash
# Start Foundry on custom port
foundry server start --port 8080

# Start flollama (it will auto-detect the port)
flollama serve --auto-start-foundry
```

### Environment Variables

```bash
# Override Foundry detection
export FOUNDRY_OLLAMA_FOUNDRY_LOCAL__API_URL=http://localhost:11454
flollama serve
```

### Debugging

```bash
# Enable verbose logging
export FOUNDRY_OLLAMA_LOGGING__LEVEL=DEBUG
flollama serve --auto-start-foundry
```

This will show:
- Foundry executable detection
- Status check results
- Auto-start attempts
- URL configuration

## Best Practices

1. **Let flollama detect Foundry**: Use `--auto-start-foundry` for convenience
2. **Check status first**: Run `foundry server status` to see if it's already running
3. **Keep Foundry running**: Foundry can stay running in the background
4. **Use default ports**: Stick with 11454 for Foundry, 11545 for flollama
5. **Check logs on errors**: Use `foundry server logs` to debug issues

## Quick Reference

| Task | Command |
|------|---------|
| Check Foundry status | `foundry server status` |
| Start Foundry | `foundry server start` |
| Start flollama (auto-detect) | `flollama serve --auto-start-foundry` |
| Stop Foundry | `foundry server stop` |
| View Foundry logs | `foundry server logs` |
| Check flollama server | `curl http://localhost:11545/health` |

---

**Now you're ready to use flollama with automatic Foundry integration!** 🚀
