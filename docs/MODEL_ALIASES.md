# Model Alias Support

## What Changed

The flollama CLI now displays **model aliases** (friendly names) instead of the full variant IDs.

## Example

### Before (Full Variant IDs)
```
┌──────────────────────────────────────────────────┐
│ NAME                                             │
├──────────────────────────────────────────────────┤
│ nemotron-3.5-asr-streaming-0.6b-generic-cpu      │
│ deepseek-r1-distill-qwen-7b-qnn-npu              │
│ openai-whisper-large-v3-turbo-generic-cpu        │
└──────────────────────────────────────────────────┘
```

### After (Aliases + Variant IDs)
```
┌─────────────────────────────────────────┬────────────────────────────────────────────┐
│ NAME                                    │ VARIANT ID                                 │
├─────────────────────────────────────────┼────────────────────────────────────────────┤
│ nemotron-3.5-asr-streaming-0.6b         │ nemotron-3.5-asr-streaming-0.6b-generic-cpu│
│ deepseek-r1-7b                          │ deepseek-r1-distill-qwen-7b-qnn-npu        │
│ whisper-large-v3-turbo                  │ openai-whisper-large-v3-turbo-generic-cpu  │
└─────────────────────────────────────────┴────────────────────────────────────────────┘
```

## Features

### 1. Display Aliases in List

```bash
$ flollama list
```

Shows:
- **NAME**: The model alias (parent name) - shorter, friendlier
- **VARIANT ID**: The full variant ID with hardware suffix
- **SIZE**: Model size (N/A for Foundry)
- **MODIFIED**: Last modified date

### 2. Use Alias for Commands

You can now use **either** the alias or the full variant ID:

```bash
# Using alias (recommended)
flollama run deepseek-r1-7b

# Using full variant ID (also works)
flollama run deepseek-r1-distill-qwen-7b-qnn-npu

# Show command with alias
flollama show whisper-large-v3-turbo
```

### 3. Show Displays Both

```bash
$ flollama show deepseek-r1-7b
```

Shows:
```markdown
# Model: deepseek-r1-7b

**Variant ID:** deepseek-r1-distill-qwen-7b-qnn-npu
**Alias:** deepseek-r1-7b
**Created:** 2026-04-07 17:01:25
**Owned by:** Microsoft

## Details
This model is provided by Microsoft Foundry Local.
```

### 4. Interactive Chat Shows Alias

```bash
$ flollama run deepseek-r1-7b

╭──────────────────────────────────╮
│ Chat with deepseek-r1-7b         │  # ← Shows alias, not full ID
│ Type /bye to exit.               │
╰──────────────────────────────────╯
```

## How It Works

### Model Structure

Foundry Local returns models with this structure:

```json
{
  "id": "deepseek-r1-distill-qwen-7b-qnn-npu",    // Full variant ID
  "parent": "deepseek-r1-7b",                      // Alias (base model)
  "owned_by": "Microsoft",
  "created": 1775581285,
  "object": "model"
}
```

The flollama CLI:
1. **Extracts** the `parent` field as the alias
2. **Displays** the alias as the primary name
3. **Accepts** both alias and full ID in commands
4. **Resolves** alias to full ID for API calls

### Code Changes

**foundry_local_ollama/foundry/client.py**
```python
# Extract parent field when parsing models
parent = model_data.get("parent")

models.append(
    Model(
        id=model_id,
        parent=parent,  # Store alias
        ...
    )
)
```

**foundry_local_ollama/cli.py**
```python
# Display alias as NAME
name = model.parent or model.id  # Fallback to ID if no parent

# Accept both alias and ID
for m in models.data:
    if m.id == model or m.parent == model:
        actual_model_id = m.id
        break
```

## Examples

### Listing Models

```bash
$ flollama list
```

Output:
```
                      Available Models                       
┌──────────────────────────────────┬──────────────────────────────────────────┐
│ NAME                             │ VARIANT ID                               │
├──────────────────────────────────┼──────────────────────────────────────────┤
│ nemotron-3.5-asr-streaming-0.6b  │ nemotron-3.5-asr-streaming-0.6b-generic-cpu│
│ deepseek-r1-7b                   │ deepseek-r1-distill-qwen-7b-qnn-npu       │
│ whisper-large-v3-turbo           │ openai-whisper-large-v3-turbo-generic-cpu │
│ qwen2.5-0.5b                     │ qwen2.5-0.5b-instruct-qnn-npu            │
│ ministral-3-3b-instruct-2512     │ ministral-3-3b-instruct-2512-generic-gpu │
│ gpt-oss-20b                      │ gpt-oss-20b-generic-gpu                  │
└──────────────────────────────────┴──────────────────────────────────────────┘
```

### Running with Alias

```bash
# Short and easy!
$ flollama run deepseek-r1-7b "What is AI?"

# Instead of:
$ flollama run deepseek-r1-distill-qwen-7b-qnn-npu "What is AI?"
```

### Model Not Found Error

If you type a wrong name:

```bash
$ flollama run wrong-model
Error: Model 'wrong-model' not found

Available models:
  - nemotron-3.5-asr-streaming-0.6b (nemotron-3.5-asr-streaming-0.6b-generic-cpu)
  - deepseek-r1-7b (deepseek-r1-distill-qwen-7b-qnn-npu)
  - whisper-large-v3-turbo (openai-whisper-large-v3-turbo-generic-cpu)
  - qwen2.5-0.5b (qwen2.5-0.5b-instruct-qnn-npu)
  - ministral-3-3b-instruct-2512 (ministral-3-3b-instruct-2512-generic-gpu)
  - gpt-oss-20b (gpt-oss-20b-generic-gpu)
```

Shows both the alias and full variant ID!

## Benefits

✅ **Easier to Type**: Use short aliases instead of long variant names  
✅ **Easier to Read**: List view is cleaner and more scannable  
✅ **Still Flexible**: Can use full variant ID if needed  
✅ **Clear Distinction**: See both base model and hardware variant  
✅ **Better UX**: Interactive chat shows friendly name  

## Migration

No migration needed! The change is backward compatible:

- ✅ Old commands with full IDs still work
- ✅ New commands with aliases work too
- ✅ API calls still use full variant IDs
- ✅ Display updated to show aliases

## Testing

```bash
# 1. Restart server
flollama serve

# 2. List models (should see aliases)
flollama list

# 3. Try using an alias
flollama run deepseek-r1-7b "Hello!"

# 4. Try using full ID (should still work)
flollama run deepseek-r1-distill-qwen-7b-qnn-npu "Hello!"

# 5. Show model info
flollama show deepseek-r1-7b
```

## Summary

The alias feature makes flollama:
- **More user-friendly** - shorter, clearer names
- **More powerful** - see both alias and variant
- **More compatible** - works with both formats

Enjoy using your models with friendlier names! 🚀
