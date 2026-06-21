#!/bin/bash

# Setup script for Foundry Local Ollama

set -e

echo "================================================"
echo "  Foundry Local Ollama - Setup"
echo "================================================"
echo

# Check Python version
echo "Checking Python version..."
python_version=$(python --version 2>&1 | awk '{print $2}')
required_version="3.12"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "Error: Python $required_version or higher is required (found: $python_version)"
    exit 1
fi
echo "✓ Python $python_version"
echo

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python -m venv .venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo

# Activate virtual environment
echo "Activating virtual environment..."
if [ -f ".venv/Scripts/activate" ]; then
    # Windows
    source .venv/Scripts/activate
else
    # Unix
    source .venv/bin/activate
fi
echo "✓ Virtual environment activated"
echo

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -e .
echo "✓ Dependencies installed"
echo

# Create config file if it doesn't exist
if [ ! -f "config.yaml" ]; then
    echo "Creating config.yaml..."
    cp config.yaml.example config.yaml
    echo "✓ config.yaml created"
    echo
    echo "  Please edit config.yaml to set your Foundry Local API URL"
else
    echo "✓ config.yaml already exists"
fi
echo

# Create examples directory if needed
mkdir -p examples
echo "✓ Examples directory ready"
echo

echo "================================================"
echo "  Setup Complete!"
echo "================================================"
echo
echo "Next steps:"
echo
echo "1. Edit config.yaml and set your Foundry Local API URL"
echo "   (Default: http://localhost:8080)"
echo
echo "2. Start the server:"
echo "   Option A: flollama serve"
echo "   Option B: python main.py"
echo
echo "3. Test it:"
echo "   Option A: flollama run phi-3-mini"
echo "   Option B: python examples/simple_test.py"
echo
echo "CLI Usage:"
echo "   flollama serve              # Start server"
echo "   flollama list               # List models"
echo "   flollama run phi-3-mini     # Interactive chat"
echo "   flollama run phi-3-mini \"Hi\"  # Single prompt"
echo "   flollama --help             # Show all commands"
echo
echo "Optional: Run mock Foundry Local for testing:"
echo "   python examples/mock_foundry_local.py"
echo
echo "For more information:"
echo "   - CLI Guide: docs/CLI.md"
echo "   - Quick Ref: docs/CLI_QUICKREF.md"
echo "   - Full Docs: QUICKSTART.md and docs/INTEGRATION.md"
echo
