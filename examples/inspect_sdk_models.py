#!/usr/bin/env python3
"""
Diagnostic script to understand SDK model structure
"""

import sys
sys.path.insert(0, '/mnt/c/Users/sergi/projects/foundry-local-ollama')

from foundry_local_ollama.utils.server import get_foundry_manager

def inspect_models():
    """Inspect the model structure from SDK"""
    manager = get_foundry_manager()
    if not manager:
        print("ERROR: Could not get Foundry manager")
        return
    
    print("=" * 80)
    print("FOUNDRY SDK MODEL INSPECTION")
    print("=" * 80)
    print()
    
    try:
        models = manager.catalog.list_models()
        print(f"Total models from SDK: {len(models)}")
        print()
        
        # Inspect first few models
        for i, model in enumerate(models[:5]):
            print(f"\n{'='*60}")
            print(f"Model {i+1}: {model.alias}")
            print(f"{'='*60}")
            print(f"  ID: {model.id}")
            print(f"  Display Name: {model.info.display_name}")
            print(f"  Model Type: {model.info.model_type}")
            print(f"  Task: {getattr(model.info, 'task', 'N/A')}")
            print(f"  Runtime: {getattr(model.info, 'runtime', 'N/A')}")
            print(f"  Size: {model.info.file_size_mb} MB")
            print(f"  is_cached: {model.is_cached}")
            print(f"  is_loaded: {model.is_loaded}")
            print(f"  supports_tool_calling: {getattr(model, 'supports_tool_calling', 'N/A')}")
            
            # Check variants
            if hasattr(model, 'variants'):
                print(f"  Variants: {len(model.variants)}")
                for j, variant in enumerate(model.variants[:5]):
                    print(f"    Variant {j+1}:")
                    print(f"      ID: {getattr(variant, 'id', 'N/A')}")
                    print(f"      Device: {getattr(variant, 'device', 'N/A')}")
                    print(f"      Display Name: {getattr(variant, 'display_name', 'N/A')}")
        
        # Check if there's deepseek in the list
        print(f"\n{'='*60}")
        print("Searching for deepseek models...")
        print(f"{'='*60}")
        deepseek_models = [m for m in models if 'deepseek' in m.alias.lower()]
        if deepseek_models:
            for m in deepseek_models:
                print(f"  - {m.alias} (cached: {m.is_cached})")
                if hasattr(m, 'variants'):
                    for v in m.variants:
                        print(f"      Variant: {getattr(v, 'device', 'N/A')} - {getattr(v, 'id', 'N/A')}")
        else:
            print("  No deepseek models found!")
            
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    inspect_models()
