# Data Consistency Comparison: foundry vs flollama list

## Foundry Model List Output (Reference)

Based on `foundry model list`, here's what the data should show:

### Sample Models (Cached)

| Model Name | Type | Size | Device | Tools | Cached |
|------------|------|------|--------|-------|--------|
| ministral-3-3b-instruct-2512 | Multimodal | 3.6 GB | GPU | ● | ● |
| deepseek-r1-7b | Chat | 3.7 GB | NPU | ○ | ● |
| gpt-oss-20b | Chat | 11.8 GB | GPU | ○ | ● |
| nemotron-3.5-asr-streaming-0.6b | Speech | 756 MB | CPU | ○ | ● |
| qwen2.5-0.5b | Chat | 442 MB | NPU | ● | ● |
| whisper-large-v3-turbo | Speech | 1.3 GB | CPU | ○ | ● |

### Sample Models (Not Cached)

| Model Name | Type | Size | Device | Tools | Cached |
|------------|------|------|--------|-------|--------|
| deepseek-r1-14b | Chat | 7.1 GB | NPU | ○ | ○ |
| mistral-7b-v0.2 | Chat | 4.1 GB | GPU | ○ | ○ |
| phi-4 | Chat | 8.4 GB | GPU | ○ | ○ |
| qwen2.5-coder-0.5b | Chat | 442 MB | NPU | ● | ○ |
| qwen3-embedding-0.6b | Embedding | 515 MB | GPU | ○ | ○ |

## Expected flollama Output

The `flollama list` command should show **exactly the same data** because it uses the same Foundry Local SDK.

### Data Sources (SDK)

Both `foundry model list` and `flollama list` get data from:

```python
from foundry_local_sdk import FoundryLocalManager

manager = FoundryLocalManager(...)
models = manager.catalog.list_models()

for model in models:
    # Fields used:
    model.alias                    # → Model Name
    model.info.model_type          # → Type (Chat, Multimodal, Speech, Embedding)
    model.info.file_size_mb        # → Size (converted to GB/MB)
    model.variants[0].device       # → Device (CPU, GPU, NPU)
    model.supports_tool_calling    # → Tools (● or ○)
    model.is_cached                # → Cached (● or ○)
```

## Comparison Checklist

### ✅ Fields That Should Match Exactly

1. **Model Name (alias)**
   - Foundry: `deepseek-r1-7b`
   - Flollama: `deepseek-r1-7b`
   - ✓ Same field: `model.alias`

2. **Type**
   - Foundry: `Chat`, `Multimodal`, `Speech`, `Embedding`
   - Flollama: Same
   - ✓ Same field: `model.info.model_type`

3. **File Size (MB)**
   - Foundry: `3802 MB` → displays as `3.7 GB`
   - Flollama: `3802 MB` → displays as `3.7 GB`
   - ✓ Same field: `model.info.file_size_mb`
   - Both use same formatting logic

4. **Device**
   - Foundry: `NPU`, `GPU`, `CPU`
   - Flollama: Same
   - ✓ Same field: `model.variants[0].device`

5. **Tools (supports_tool_calling)**
   - Foundry: `●` = True, `○` = False
   - Flollama: `●` = True, `○` = False
   - ✓ Same field: `model.supports_tool_calling`

6. **Cached (is_cached)**
   - Foundry: `●` = True, `○` = False
   - Flollama: `●` = True, `○` = False
   - ✓ Same field: `model.is_cached`

## Expected Consistency

Since both tools use **the exact same SDK** and **the same fields**, the data MUST be identical:

```
foundry model list:
  └─> FoundryLocalManager.catalog.list_models()
      └─> model.alias, model.info.model_type, etc.

flollama list:
  └─> get_all_models_sdk()
      └─> FoundryLocalManager.catalog.list_models()
          └─> model.alias, model.info.model_type, etc.
```

## Testing the Consistency

### Manual Test

Run both commands and compare side-by-side:

```powershell
# Terminal 1
foundry model list

# Terminal 2  
flollama list
```

### What to Check

For each model, verify:

1. **Model Name** - Should be identical
2. **Type** - Should be identical
3. **Size** - Should be identical (both show GB/MB)
4. **Device** - Should be identical
5. **Tools** - Should show same ● or ○
6. **Cached** - Should show same ● or ○

### Example: deepseek-r1-7b

**Foundry:**
```
deepseek-r1-7b | Chat | 3.7 GB | NPU | ○ | ●
```

**Flollama (should match):**
```
deepseek-r1-7b | Chat | 3.7 GB | NPU | ○ | ●
```

## Potential Differences

### 1. Size Display Format

Both convert MB to GB using same logic:
```python
def format_size_mb(size_mb):
    if size_mb < 1024:
        return f"{size_mb:.0f} MB"
    else:
        return f"{size_mb / 1024:.1f} GB"
```

**Possible minor difference:**
- Foundry: `3.6 GB`
- Flollama: `3.6 GB`
- ✓ Should match (uses standard rounding)

### 2. Device Field

If device is not in `model.variants[0].device`, flollama falls back to parsing variant ID:

```python
if "npu" in variant_id.lower():
    device = "NPU"
elif "gpu" in variant_id.lower():
    device = "GPU"
elif "cpu" in variant_id.lower():
    device = "CPU"
```

**This is a fallback only** - normally both get device from same SDK field.

### 3. Model Order

Order might differ if not sorted, but data should be identical.

## Known Issues from Previous Output

From the user's earlier flollama output, we saw:

```
│ phi-4-reasoning        │ N/A  │ ~    │ N/A    │   ○   │   ○    │
│ qwen2.5-coder-0.5b     │ N/A  │ 0.5B │ N/A    │   ○   │   ○    │
```

This showed "N/A" everywhere, which meant the SDK data wasn't being retrieved.

**After the fix** (`get_all_models_sdk()` in one call), it should now show:

```
│ phi-4-reasoning        │ Chat │ 8.4 GB │ GPU    │   ○   │   ○    │
│ qwen2.5-coder-0.5b     │ Chat │ 442 MB │ NPU    │   ●   │   ○    │
```

## Verification Steps

1. **Check SDK is working:**
   ```powershell
   # If this works, SDK is functional
   python -c "from foundry_local_sdk import FoundryLocalManager; print('SDK OK')"
   ```

2. **Run flollama list:**
   ```powershell
   flollama list
   ```

3. **Compare with foundry:**
   ```powershell
   foundry model list
   ```

4. **Spot check a few models:**
   - Pick 3-5 models
   - Compare all 6 fields
   - Should match exactly

## Summary

**Expected Result:** 100% data consistency

**Why:** Both tools use the same SDK, same fields, same data source

**What to watch for:**
- ✓ Model names match
- ✓ Types match (Chat, Multimodal, Speech, Embedding)
- ✓ Sizes match (in GB/MB)
- ✓ Devices match (CPU, GPU, NPU)
- ✓ Tools match (● or ○)
- ✓ Cached match (● or ○)

**If data differs:** There's a bug in how we're extracting or formatting SDK data

**Current status:** After the fix to use `get_all_models_sdk()`, the data should now match. The user should verify by running both commands side-by-side.
