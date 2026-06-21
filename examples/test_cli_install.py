#!/usr/bin/env python3
"""
Test script to verify flollama CLI installation and basic functionality
"""

import subprocess
import sys
import time


def run_command(cmd, check=True):
    """Run a command and return output"""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if check and result.returncode != 0:
            print(f"❌ Command failed: {cmd}")
            print(f"   Error: {result.stderr}")
            return None
        return result.stdout
    except subprocess.TimeoutExpired:
        print(f"⏱️  Command timeout: {cmd}")
        return None
    except Exception as e:
        print(f"❌ Error running command: {e}")
        return None


def test_cli_installed():
    """Test if flollama is installed"""
    print("1. Testing flollama installation...")
    output = run_command("flollama --version", check=False)
    if output and "0.1.0" in output:
        print(f"   ✓ flollama is installed")
        return True
    else:
        print("   ℹ️  flollama not in PATH, trying python script...")
        output = run_command("python flollama.py --version", check=False)
        if output and "0.1.0" in output:
            print("   ✓ flollama.py works")
            return True
        else:
            print("   ❌ flollama not available")
            print("   Run: pip install -e .")
            return False


def test_help():
    """Test help command"""
    print("\n2. Testing help command...")
    output = run_command("flollama --help", check=False)
    if output and "Foundry Local Ollama" in output:
        print("   ✓ Help command works")
        return True
    else:
        print("   ❌ Help command failed")
        return False


def test_server_running():
    """Test if server is running"""
    print("\n3. Checking if server is running...")
    import requests
    try:
        response = requests.get("http://localhost:11545/health", timeout=2)
        if response.status_code == 200:
            print("   ✓ Server is running at http://localhost:11545")
            return True
    except:
        pass
    
    print("   ℹ️  Server is not running")
    print("   Start with: flollama serve")
    return False


def test_list_command(server_running):
    """Test list command"""
    print("\n4. Testing list command...")
    if not server_running:
        print("   ⏭️  Skipping (server not running)")
        return False
    
    output = run_command("flollama list", check=False)
    if output:
        if "Available Models" in output or "No models" in output:
            print("   ✓ List command works")
            return True
    print("   ❌ List command failed")
    return False


def test_show_command(server_running):
    """Test show command"""
    print("\n5. Testing show command...")
    if not server_running:
        print("   ⏭️  Skipping (server not running)")
        return False
    
    # Try to get first model
    import requests
    try:
        response = requests.get("http://localhost:11545/v1/models", timeout=2)
        if response.status_code == 200:
            models = response.json().get("data", [])
            if models:
                model_id = models[0]["id"]
                output = run_command(f"flollama show {model_id}", check=False)
                if output and model_id in output:
                    print(f"   ✓ Show command works (tested with {model_id})")
                    return True
    except:
        pass
    
    print("   ℹ️  Show command not tested (no models available)")
    return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("  flollama CLI Test Suite")
    print("=" * 60)
    print()
    
    results = []
    
    # Test installation
    results.append(("Installation", test_cli_installed()))
    
    if not results[0][1]:
        print("\n❌ Installation test failed. Please install first:")
        print("   pip install -e .")
        sys.exit(1)
    
    # Test help
    results.append(("Help", test_help()))
    
    # Test server
    server_running = test_server_running()
    results.append(("Server", server_running))
    
    # Test list
    results.append(("List", test_list_command(server_running)))
    
    # Test show
    results.append(("Show", test_show_command(server_running)))
    
    # Summary
    print("\n" + "=" * 60)
    print("  Test Summary")
    print("=" * 60)
    
    passed = 0
    failed = 0
    skipped = 0
    
    for name, result in results:
        if result:
            print(f"  ✓ {name}")
            passed += 1
        elif result is False:
            print(f"  ❌ {name}")
            failed += 1
        else:
            print(f"  ⏭️  {name} (skipped)")
            skipped += 1
    
    print()
    print(f"  Passed: {passed}, Failed: {failed}, Skipped: {skipped}")
    print("=" * 60)
    
    if not server_running:
        print("\nℹ️  To test all features, start the server:")
        print("   Terminal 1: flollama serve")
        print("   Terminal 2: python examples/test_cli_install.py")
    
    print("\n✅ CLI installation verified!")
    print("\nTry these commands:")
    print("  flollama --help")
    print("  flollama serve")
    print("  flollama list")
    print("  flollama run phi-3-mini")
    print()


if __name__ == "__main__":
    main()
