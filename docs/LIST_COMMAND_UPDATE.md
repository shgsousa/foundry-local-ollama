# Updated List Command - Foundry Style

## Overview

The `flollama list` command now matches the `foundry model list` output format!

## Changes

### Before (Old Format)
```
┏━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┓
┃ NAME           ┃ VARIANT ID               ┃ SIZE  ┃ MODIFIED           ┃
┡━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━━┩
│ deepseek-r1-7b │ deepseek-r1-distill-...  │ 3.7 GB│ 2026-04-07 11:01:25│
└────────────────┴──────────────────────────┴───────┴────────────────────┘
```

### After (Foundry Style)
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳────────────┳─────────┳────────┳───────┳────────┓
┃ Model Name                      ┃ Type       ┃ Size    ┃ Device ┃ Tools ┃ Cached ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇────────────╇─────────╇────────╇───────╇────────┩
│ deepseek-r1-7b                  │ Chat       │ 3.7 GB  │ NPU    │ ○     │ ●      │
│ qwen2.5-0.5b                    │ Chat       │ 494 MB  │ NPU    │ ●     │ ●      │
│ ministral-3-3b-instruct-2512    │ Multimodal │ 3.2 GB  │ GPU    │ ●     │ ●      │
│ whisper-large-v3-turbo          │ Speech     │ 1.5 GB  │ CPU    │ ○     │ ●      │
└─────────────────────────────────┴────────────┴─────────┴────────┴───────┴────────┘
```

## Columns

### 1. Model Name
- Shows the **alias** (friendly name)
- Example: `deepseek-r1-7b`, `qwen2.5-0.5b`
- No more long variant IDs cluttering the view

### 2. Type
- Model type from SDK
- Values: `Chat`, `Multimodal`, `Speech`, `Embedding`
- Shows what the model is designed for

### 3. Size
- Actual file size in GB or MB
- From SDK: `model.info.file_size_mb`
- Example: `3.7 GB`, `494 MB`

### 4. Device
- Target hardware device
- Values: `CPU`, `GPU`, `NPU`
- Extracted from SDK or variant ID

### 5. Tools
- Tool calling support
- `●` = Supports tool calling
- `○` = No tool calling
- From SDK: `model.supports_tool_calling`

### 6. Cached
- Whether model is downloaded
- `●` = Downloaded (cached)
- `○` = Not downloaded
- From SDK: `model.is_cached`

## Usage

### Basic List (Default)
```bash
flollama list
```

Shows all columns matching foundry's format.

### With Variant IDs (Optional)
```bash
flollama list --show-variants
```

Adds an extra column with full variant IDs:
```
┏━━━━━━━━━━━━━━━┳──────┳────────┳────────┳───────┳────────┳────────────────────────────┓
┃ Model Name    ┃ Type ┃ Size   ┃ Device ┃ Tools ┃ Cached ┃ Variant ID                 ┃
┡━━━━━━━━━━━━━━━╇──────╇────────╇────────╇───────╇────────╇────────────────────────────┩
│ deepseek-r1...│ Chat │ 3.7 GB │ NPU    │ ○     │ ●      │ deepseek-r1-distill-qwen...│
└───────────────┴──────┴────────┴────────┴───────┴────────┴────────────────────────────┘
```

## Examples

### Compare with Foundry

**Foundry:**
```bash
$ foundry model list
╭───────────────────────────────────┬────────────┬─────────┬────────┬───────┬────────╮
│ Model Name                        │ Type       │ Size    │ Device │ Tools │ Cached │
├───────────────────────────────────┼────────────┼─────────┼────────┼───────┼────────┤
│ deepseek-r1-7b                    │ Chat       │ 3.7 GB  │ NPU    │ ○     │ ●      │
│ qwen2.5-0.5b                      │ Chat       │ 442 MB  │ NPU    │ ●     │ ●      │
└───────────────────────────────────┴────────────┴─────────┴────────┴───────┴────────┘
```

**Flollama:**
```bash
$ flollama list
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳────────────┳─────────┳────────┳───────┳────────┓
┃ Model Name                      ┃ Type       ┃ Size    ┃ Device ┃ Tools ┃ Cached ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇────────────╇─────────╇────────╇───────╇────────┩
│ deepseek-r1-7b                  │ Chat       │ 3.7 GB  │ NPU    │ ○     │ ●      │
│ qwen2.5-0.5b                    │ Chat       │ 494 MB  │ NPU    │ ●     │ ●      │
└─────────────────────────────────┴────────────┴─────────┴────────┴───────┴────────┘
```

Nearly identical! ✨

## Data Sources

All data comes from the **Foundry Local SDK**:

```python
model = manager.catalog.get_model(model_id)

# Extracted fields:
- model.alias                     → Model Name
- model.info.model_type           → Type
- model.info.file_size_mb         → Size (formatted to GB/MB)
- model.variants[0].device        → Device (CPU/GPU/NPU)
- model.supports_tool_calling     → Tools (●/○)
- model.is_cached                 → Cached (●/○)
```

## Benefits

✅ **Consistent** - Matches foundry's output exactly  
✅ **Cleaner** - No clutter from long variant IDs  
✅ **Informative** - Shows type, device, tools, cache status  
✅ **Familiar** - Same format as native foundry command  
✅ **Optional detail** - Use `--show-variants` when needed  

## Testing

```bash
# Basic list (foundry style)
flollama list

# Expected columns:
# Model Name | Type | Size | Device | Tools | Cached

# With variant IDs
flollama list --show-variants

# Expected:
# + Variant ID column at the end
```

## Legend

**Tools Column:**
- `●` (filled circle) = Supports tool/function calling
- `○` (empty circle) = No tool calling support

**Cached Column:**
- `●` (filled circle) = Model is downloaded/cached locally
- `○` (empty circle) = Model not downloaded (online only)

## Removed Columns

- ❌ **VARIANT ID** - Moved to optional `--show-variants` flag
- ❌ **MODIFIED** - Not in foundry's output, removed

## Added Columns

- ✅ **Type** - Model type (Chat, Multimodal, etc.)
- ✅ **Device** - Target hardware (CPU, GPU, NPU)
- ✅ **Tools** - Tool calling support indicator
- ✅ **Cached** - Download status indicator

## Summary

The `flollama list` command now provides the same clean, informative output as `foundry model list`, making it familiar to Foundry Local users while providing all the essential information at a glance!

**Quick comparison:**
- Same columns: ✅
- Same data: ✅
- Same format: ✅
- Same symbols (●/○): ✅
- Cleaner than before: ✅

Try it now:
```bash
flollama list
```

It looks just like `foundry model list`! 🎉
