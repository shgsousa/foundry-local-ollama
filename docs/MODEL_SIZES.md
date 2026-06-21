# Model Size Display Feature

## Overview

The flollama CLI now displays model sizes! Sizes are shown in two ways:

1. **Fast Mode** (default): Estimates size from model name (e.g., "7B" from "deepseek-r1-7b")
2. **Detailed Mode**: Fetches actual file sizes from Foundry Local

## Usage

### Quick List (Default)

```bash
$ flollama list
```

Shows approximate sizes extracted from model names:

```
                      Available Models                       
┌──────────────────────────────────┬──────────────────────────────────┬──────┐
│ NAME                             │ VARIANT ID                       │ SIZE │
├──────────────────────────────────┼──────────────────────────────────┼──────┤
│ nemotron-3.5-asr-streaming-0.6b  │ nemotron-3.5-asr-streaming-...   │ 0.6B │
│ deepseek-r1-7b                   │ deepseek-r1-distill-qwen-7b-...  │ 7B   │
│ qwen2.5-0.5b                     │ qwen2.5-0.5b-instruct-qnn-npu    │ 0.5B │
│ ministral-3-3b-instruct-2512     │ ministral-3-3b-instruct-2512-... │ 3B   │
│ gpt-oss-20b                      │ gpt-oss-20b-generic-gpu          │ 20B  │
│ whisper-large-v3-turbo           │ openai-whisper-large-v3-turbo-...│ ~    │
└──────────────────────────────────┴──────────────────────────────────┴──────┘

Tip: Use --detailed to show actual file sizes (slower)
```

**Legend:**
- `7B`, `0.5B`, etc. = Estimated parameter count from model name
- `~` = Size couldn't be estimated from name

### Detailed List (Accurate Sizes)

```bash
$ flollama list --detailed
```

Fetches actual file sizes from Foundry Local:

```
                      Available Models                       
┌──────────────────────────────────┬──────────────────────────────────┬─────────┐
│ NAME                             │ VARIANT ID                       │ SIZE    │
├──────────────────────────────────┼──────────────────────────────────┼─────────┤
│ nemotron-3.5-asr-streaming-0.6b  │ nemotron-3.5-asr-streaming-...   │ 612 MB  │
│ deepseek-r1-7b                   │ deepseek-r1-distill-qwen-7b-...  │ 3.7 GB  │
│ qwen2.5-0.5b                     │ qwen2.5-0.5b-instruct-qnn-npu    │ 494 MB  │
│ ministral-3-3b-instruct-2512     │ ministral-3-3b-instruct-2512-... │ 3.2 GB  │
│ gpt-oss-20b                      │ gpt-oss-20b-generic-gpu          │ 20.5 GB │
│ whisper-large-v3-turbo           │ openai-whisper-large-v3-turbo-...│ 1.5 GB  │
└──────────────────────────────────┴──────────────────────────────────┴─────────┘
```

**Note:** `--detailed` is slower because it queries Foundry for each model.

### Show Model Info (Always Detailed)

```bash
$ flollama show deepseek-r1-7b
```

Shows complete model information including actual size:

```markdown
╭─────────────────────────────────────────────╮
│ Model: deepseek-r1-7b                       │
│                                             │
│ # Model: deepseek-r1-7b                     │
│                                             │
│ **Variant ID:** deepseek-r1-distill-qwen-7b-qnn-npu │
│ **Alias:** deepseek-r1-7b                   │
│ **Created:** 2026-04-07 11:01:25            │
│ **Owned by:** Microsoft                     │
│ **Size:** 3.7 GB                            │
│ **Device:** Npu                             │
│ **Context Length:** 4,096 tokens            │
│                                             │
│ ## Details                                  │
│ This model is provided by Microsoft         │
│ Foundry Local.                              │
╰─────────────────────────────────────────────╯
```

## How It Works

### Fast Mode (Size Extraction)

Extracts size from model names using pattern matching:

```python
# Examples:
"deepseek-r1-7b"           → "7B"
"qwen2.5-0.5b"            → "0.5B"
"gpt-oss-20b"             → "20B"
"ministral-3-3b"          → "3B"
"whisper-large-v3-turbo"  → "~" (no size in name)
```

**Pattern:** Looks for numbers followed by "b" (billion parameters)

### Detailed Mode (Foundry API)

Calls `foundry model info <model-id> -o json` for each model:

```json
{
  "model": {
    "fileSizeMb": 3802,
    "device": "Npu",
    "contextLength": 4096,
    ...
  }
}
```

Then formats the size:
- < 1024 MB → Shows as MB (e.g., "612 MB")
- >= 1024 MB → Shows as GB (e.g., "3.7 GB")

## Performance

### Fast Mode
- **Speed**: Instant (no API calls)
- **Accuracy**: Approximate (parameter count, not file size)
- **Use When**: Quickly browsing models

### Detailed Mode
- **Speed**: ~1-2 seconds per model
- **Accuracy**: Exact file size in MB/GB
- **Use When**: Need precise size information

## Examples

### Compare Modes

```bash
# Fast - see approximate sizes instantly
$ flollama list
# Shows: 7B, 0.5B, 20B, etc.

# Detailed - see exact file sizes
$ flollama list --detailed
# Shows: 3.7 GB, 494 MB, 20.5 GB, etc.
```

### Use in Scripts

```bash
# Get model info with size
model_info=$(flollama show deepseek-r1-7b)

# List all models with exact sizes
flollama list --detailed > models.txt
```

### Filter by Size

```bash
# Fast: Find small models (< 1B parameters)
flollama list | grep "0\\..*B"

# Detailed: Find models under 1GB
flollama list --detailed | grep "MB"
```

## Size Format

| Raw Size (MB) | Displayed As | Example Models |
|--------------|--------------|----------------|
| 494 MB       | 494 MB       | qwen2.5-0.5b |
| 612 MB       | 612 MB       | nemotron-3.5-asr-streaming-0.6b |
| 1,536 MB     | 1.5 GB       | whisper-large-v3-turbo |
| 3,802 MB     | 3.7 GB       | deepseek-r1-7b |
| 20,480 MB    | 20.5 GB      | gpt-oss-20b |

## Tips

1. **Quick browsing**: Use default `flollama list` (fast)
2. **Disk planning**: Use `flollama list --detailed` (accurate)
3. **Model details**: Use `flollama show <model>` (always detailed)
4. **Scripting**: Parse `--detailed` output for exact sizes

## Technical Details

### Functions Added

**foundry_local_ollama/utils/server.py:**
- `get_model_info(model_id)` - Fetches model info from Foundry
- `extract_size_from_name(name)` - Extracts size from model name
- `format_size_mb(size_mb)` - Formats MB to human-readable

**CLI Updates:**
- `flollama list --detailed` - New flag for detailed sizes
- `flollama show` - Always shows detailed size info

### API Used

```bash
# Foundry command used for detailed info:
foundry model info <model-id> -o json

# Returns:
{
  "model": {
    "fileSizeMb": 3802,
    "device": "Npu",
    "contextLength": 4096,
    ...
  }
}
```

## Troubleshooting

### Size shows "~"
- **Reason**: Model name doesn't contain size pattern (e.g., "7b")
- **Solution**: Use `--detailed` flag or `show` command

### Detailed mode is slow
- **Reason**: Queries Foundry for each model individually
- **Solution**: Normal behavior; use default mode for quick browsing

### Size shows "N/A"
- **Reason**: Foundry API didn't return size info
- **Solution**: Check if model is fully downloaded: `foundry model info <id>`

## Summary

✅ **Fast Mode (default)**: Approximate sizes from names (7B, 0.5B, etc.)  
✅ **Detailed Mode**: Exact file sizes from Foundry (3.7 GB, 494 MB, etc.)  
✅ **Show Command**: Always shows exact size + extra details  
✅ **Human-readable**: Automatic MB/GB formatting  

Try it now:
```bash
flollama list              # Fast
flollama list --detailed   # Accurate
flollama show deepseek-r1-7b  # Complete info
```
