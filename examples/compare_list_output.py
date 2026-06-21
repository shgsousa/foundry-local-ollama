#!/usr/bin/env python3
"""
Compare flollama list output with foundry model list output
"""

import subprocess
import json
import sys

def get_foundry_models():
    """Get models from foundry CLI"""
    try:
        result = subprocess.run(
            ["foundry", "model", "list", "-o", "json"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            data = json.loads(result.stdout)
            return data.get("models", [])
        else:
            print(f"Error getting foundry models: {result.stderr}")
            return []
    except Exception as e:
        print(f"Error: {e}")
        return []


def get_flollama_models():
    """Get models from SDK directly (same way flollama list does)"""
    try:
        from foundry_local_ollama.utils.server import get_all_models_sdk
        return get_all_models_sdk()
    except Exception as e:
        print(f"Error getting flollama models: {e}")
        return []


def compare_models():
    """Compare the two lists"""
    print("=" * 80)
    print("COMPARING: foundry model list vs flollama list")
    print("=" * 80)
    print()
    
    foundry_models = get_foundry_models()
    flollama_models = get_flollama_models()
    
    print(f"Foundry models: {len(foundry_models)}")
    print(f"Flollama models: {len(flollama_models)}")
    print()
    
    if not foundry_models or not flollama_models:
        print("ERROR: Could not retrieve models from one or both sources")
        return
    
    # Create lookup by alias
    foundry_by_alias = {m.get("alias") or m.get("name"): m for m in foundry_models}
    flollama_by_alias = {m["alias"]: m for m in flollama_models}
    
    # Find common models (cached ones)
    cached_foundry = {alias: m for alias, m in foundry_by_alias.items() if m.get("isCached")}
    
    print(f"Cached models in foundry: {len(cached_foundry)}")
    print()
    
    # Compare the cached models
    print("COMPARISON OF CACHED MODELS:")
    print("=" * 80)
    print(f"{'Model Name':<30} {'Field':<15} {'Foundry':<20} {'Flollama':<20} {'Match'}")
    print("-" * 80)
    
    issues = []
    
    for alias in sorted(cached_foundry.keys()):
        foundry_model = cached_foundry[alias]
        flollama_model = flollama_by_alias.get(alias)
        
        if not flollama_model:
            print(f"{alias:<30} {'MISSING':<15} {'Present':<20} {'Missing':<20} ✗")
            issues.append(f"{alias}: Missing in flollama")
            continue
        
        # Compare fields
        comparisons = [
            ("Type", foundry_model.get("modelType"), flollama_model.get("model_type")),
            ("Size (MB)", foundry_model.get("fileSizeMb"), flollama_model.get("file_size_mb")),
            ("Device", foundry_model.get("device"), flollama_model.get("device")),
            ("Tools", foundry_model.get("supportsToolCalling"), flollama_model.get("supports_tool_calling")),
            ("Cached", foundry_model.get("isCached"), flollama_model.get("is_cached")),
        ]
        
        for field_name, foundry_val, flollama_val in comparisons:
            # Normalize values for comparison
            if field_name == "Type" and foundry_val is None:
                foundry_val = "Chat"
            if field_name == "Type" and flollama_val is None:
                flollama_val = "Chat"
                
            match = "✓" if foundry_val == flollama_val else "✗"
            
            foundry_str = str(foundry_val) if foundry_val is not None else "None"
            flollama_str = str(flollama_val) if flollama_val is not None else "None"
            
            print(f"{alias:<30} {field_name:<15} {foundry_str:<20} {flollama_str:<20} {match}")
            
            if match == "✗":
                issues.append(f"{alias} - {field_name}: foundry={foundry_val}, flollama={flollama_val}")
        
        print()
    
    # Summary
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    if issues:
        print(f"Found {len(issues)} inconsistencies:")
        for issue in issues[:10]:  # Show first 10
            print(f"  - {issue}")
        if len(issues) > 10:
            print(f"  ... and {len(issues) - 10} more")
    else:
        print("✓ All cached models match perfectly!")
    
    print()
    
    # Sample comparison for display
    print("SAMPLE MODELS (First 5 cached):")
    print("=" * 80)
    for alias in sorted(cached_foundry.keys())[:5]:
        foundry_model = cached_foundry[alias]
        flollama_model = flollama_by_alias.get(alias, {})
        
        print(f"\nModel: {alias}")
        print(f"  Foundry:  Type={foundry_model.get('modelType', 'N/A'):<12} Size={foundry_model.get('fileSizeMb', 0):<8.0f}MB Device={foundry_model.get('device', 'N/A'):<4} Tools={foundry_model.get('supportsToolCalling', False)} Cached={foundry_model.get('isCached', False)}")
        print(f"  Flollama: Type={flollama_model.get('model_type', 'N/A'):<12} Size={flollama_model.get('file_size_mb', 0):<8.0f}MB Device={flollama_model.get('device', 'N/A'):<4} Tools={flollama_model.get('supports_tool_calling', False)} Cached={flollama_model.get('is_cached', False)}")


if __name__ == "__main__":
    compare_models()
