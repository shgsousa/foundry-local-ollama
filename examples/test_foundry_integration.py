#!/usr/bin/env python3
"""
Test Foundry integration
"""

import sys
from foundry_local_ollama.utils.server import (
    find_foundry_executable,
    get_foundry_status,
    start_foundry_server,
)

def main():
    print("=" * 60)
    print("  Foundry Integration Test")
    print("=" * 60)
    print()
    
    # Test 1: Find executable
    print("1. Finding Foundry executable...")
    foundry_exe = find_foundry_executable()
    if foundry_exe:
        print(f"   ✓ Found: {foundry_exe}")
    else:
        print("   ✗ Foundry executable not found")
        print("\n   Searched locations:")
        print("   - C:\\Users\\<USERNAME>\\AppData\\Local\\Microsoft\\WindowsApps\\foundry.exe")
        print("   - PATH")
        print("\n   Please ensure Foundry is installed.")
        return False
    
    print()
    
    # Test 2: Check status
    print("2. Checking Foundry status...")
    status = get_foundry_status()
    if status:
        state = status.get('state', 'Unknown')
        url = status.get('url', 'Unknown')
        pid = status.get('pid', 'Unknown')
        
        print(f"   ✓ Foundry is running")
        print(f"     State: {state}")
        print(f"     URL:   {url}")
        print(f"     PID:   {pid}")
        
        if state in ['Ready', 'Running']:
            print("\n   ✓ Foundry is ready to use!")
            print(f"\n   You can now start flollama server:")
            print(f"     flollama serve")
            print(f"\n   Or with auto-detection:")
            print(f"     flollama serve --auto-start-foundry")
            return True
    else:
        print("   ℹ Foundry is not running")
        print("\n   You can start it with:")
        print("     foundry server start")
        print("\n   Or let flollama start it:")
        print("     flollama serve --auto-start-foundry")
        print("\n   Note: Your Foundry is already running on port 11454!")
        print("         Run 'foundry status' to verify.")
        
        # Ask if user wants to start it
        print()
        try:
            response = input("   Do you want to start Foundry now? (y/n): ")
            if response.lower() == 'y':
                print("\n3. Starting Foundry...")
                status = start_foundry_server()
                if status:
                    print(f"   ✓ Foundry started successfully")
                    print(f"     URL: {status.get('url')}")
                    return True
                else:
                    print("   ✗ Failed to start Foundry")
                    print("   Try manually: foundry server start")
                    return False
        except KeyboardInterrupt:
            print("\n\n   Skipped.")
            return False
    
    return False


if __name__ == "__main__":
    print()
    success = main()
    print()
    print("=" * 60)
    if success:
        print("  ✓ Foundry integration is working!")
    else:
        print("  See docs/FOUNDRY_INTEGRATION.md for help")
    print("=" * 60)
    print()
    
    sys.exit(0 if success else 1)
