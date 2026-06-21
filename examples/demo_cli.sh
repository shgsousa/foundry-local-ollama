#!/bin/bash

# Demo script for flollama CLI

echo "=================================="
echo "  flollama CLI Demo"
echo "=================================="
echo

# Check if server is running
echo "1. Checking if server is running..."
if curl -s http://localhost:11545/health > /dev/null 2>&1; then
    echo "✓ Server is running"
else
    echo "✗ Server is not running"
    echo ""
    echo "Please start the server first:"
    echo "  flollama serve"
    echo ""
    echo "Or run in another terminal:"
    echo "  Terminal 1: flollama serve"
    echo "  Terminal 2: bash examples/demo_cli.sh"
    exit 1
fi

echo

# List models
echo "2. Listing available models..."
flollama list
echo

# Show model info
echo "3. Showing model information..."
read -p "Enter a model name from above (or press Enter to skip): " model_name
if [ -n "$model_name" ]; then
    flollama show "$model_name"
    echo
fi

# Single prompt
echo "4. Testing single prompt..."
echo "Asking: 'What is 2+2?'"
flollama run "${model_name:-phi-3-mini}" "What is 2+2?"
echo

# Interactive mode option
echo "5. Interactive chat demo"
echo ""
read -p "Do you want to try interactive chat? (y/n): " response
if [ "$response" = "y" ] || [ "$response" = "Y" ]; then
    echo ""
    echo "Starting interactive chat..."
    echo "Type /bye to exit the chat"
    echo ""
    flollama run "${model_name:-phi-3-mini}"
else
    echo "Skipping interactive chat"
fi

echo
echo "=================================="
echo "  Demo Complete!"
echo "=================================="
echo
echo "Try these commands:"
echo "  flollama run phi-3-mini \"Tell me a joke\""
echo "  flollama run phi-3-mini --verbose"
echo "  flollama list"
echo "  flollama show phi-3-mini --verbose"
echo
