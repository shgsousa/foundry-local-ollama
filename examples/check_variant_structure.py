#!/usr/bin/env python3
"""
Quick diagnostic to check variant structure
"""
import sys
sys.path.insert(0, '/mnt/c/Users/sergi/projects/foundry-local-ollama')

from foundry_local_ollama.utils.server import get_foundry_manager

manager = get_foundry_manager()
if manager:
    models = manager.catalog.list_models()
    
    # Find a model with variants
    for model in models[:3]:
        print(f"\n{'='*60}")
        print(f"Model: {model.alias}")
        print(f"{'='*60}")
        
        if hasattr(model, 'variants') and model.variants:
            print(f"Number of variants: {len(model.variants)}")
            
            for i, variant in enumerate(model.variants[:3]):
                print(f"\n  Variant {i+1}:")
                print(f"    Type: {type(variant)}")
                print(f"    Dir: {[x for x in dir(variant) if not x.startswith('_')][:20]}")
                
                # Try different ways to get device
                print(f"    hasattr device: {hasattr(variant, 'device')}")
                print(f"    getattr device: {getattr(variant, 'device', 'NO ATTR')}")
                
                if hasattr(variant, 'id'):
                    print(f"    ID: {variant.id}")
                if hasattr(variant, 'display_name'):
                    print(f"    Display Name: {variant.display_name}")
                
                # Print all attributes
                for attr in ['device', 'runtime', 'hardware', 'variant_type', 'variant_id']:
                    if hasattr(variant, attr):
                        print(f"    {attr}: {getattr(variant, attr)}")
        else:
            print("  No variants")
        
        break
