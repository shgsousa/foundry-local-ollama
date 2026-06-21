#!/usr/bin/env python3
"""Debug: Check what variants SDK returns"""
import sys
sys.path.insert(0, '/mnt/c/Users/sergi/projects/foundry-local-ollama')

from foundry_local_ollama.utils.server import get_foundry_manager

manager = get_foundry_manager()
if manager:
    models = manager.catalog.list_models()
    
    # Check deepseek model specifically
    for model in models:
        if 'deepseek' in model.alias.lower() or 'ministral' in model.alias.lower():
            print(f"\n{'='*70}")
            print(f"Model: {model.alias}")
            print(f"{'='*70}")
            print(f"ID: {model.id}")
            print(f"is_cached: {model.is_cached}")
            
            if hasattr(model, 'variants') and model.variants:
                print(f"\nNumber of variants: {len(model.variants)}")
                for i, v in enumerate(model.variants):
                    print(f"\n  Variant {i+1}:")
                    print(f"    ID: {getattr(v, 'id', 'NO ID')}")
                    print(f"    is_cached: {getattr(v, 'is_cached', 'NO ATTR')}")
                    print(f"    Type: {type(v)}")
                    # List all attributes
                    attrs = [x for x in dir(v) if not x.startswith('_')]
                    print(f"    Attributes: {attrs[:15]}")
            else:
                print("  No variants attribute or empty")
            
            if model.alias == 'deepseek-r1-7b':
                break
