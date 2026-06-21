#!/usr/bin/env python3
"""Test SDK model listing directly"""
import sys
sys.path.insert(0, '/mnt/c/Users/sergi/projects/foundry-local-ollama')

from foundry_local_sdk import FoundryLocalManager, Configuration

print("Initializing SDK...")
config = Configuration(app_name="debug_test", log_level="error")
manager = FoundryLocalManager(config)

print("\nGetting models from SDK...")
models = manager.catalog.list_models()

print(f"\nTotal models: {len(models)}")

# Check for deepseek
deepseek_models = [m for m in models if 'deepseek' in m.alias.lower()]
print(f"Deepseek models found: {len(deepseek_models)}")

if deepseek_models:
    for m in deepseek_models:
        print(f"\n  - {m.alias}")
        print(f"    ID: {m.id}")
        print(f"    Cached: {m.is_cached}")
        if hasattr(m, 'variants'):
            print(f"    Variants: {len(m.variants) if m.variants else 0}")
else:
    print("\nNo deepseek models in SDK response!")
    print("\nFirst 5 models:")
    for m in models[:5]:
        print(f"  - {m.alias} (cached: {m.is_cached})")

# Check ministral
ministral = [m for m in models if 'ministral' in m.alias.lower()]
if ministral:
    m = ministral[0]
    print(f"\nMinistral model: {m.alias}")
    print(f"  ID: {m.id}")
    print(f"  Cached: {m.is_cached}")
    if hasattr(m, 'variants') and m.variants:
        print(f"  Variants ({len(m.variants)}):")
        for v in m.variants[:3]:
            v_id = getattr(v, 'id', 'no id')
            v_cached = getattr(v, 'is_cached', '?')
            print(f"    - {v_id} (cached: {v_cached})")
