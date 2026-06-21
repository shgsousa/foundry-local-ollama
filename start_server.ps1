#!/usr/bin/env pwsh
# Quick start script for PowerShell

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Foundry Local Ollama - Quick Start" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if server is running
try {
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:11434/health" -TimeoutSec 2 -ErrorAction SilentlyContinue
    if ($response.StatusCode -eq 200) {
        Write-Host "[OK] Server is already running!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Testing server..." -ForegroundColor Yellow
        flollama list
        Write-Host ""
        Write-Host "Server is ready! Try:" -ForegroundColor Green
        Write-Host "  flollama list"
        Write-Host "  flollama run phi-3-mini"
        exit 0
    }
} catch {
    # Server not running, continue
}

Write-Host "[INFO] Server is not running." -ForegroundColor Yellow
Write-Host ""
Write-Host "Choose an option:" -ForegroundColor Cyan
Write-Host "  1) Start with Mock Foundry Local (for testing)"
Write-Host "  2) Start with Real Foundry Local"
Write-Host "  3) Exit"
Write-Host ""

$choice = Read-Host "Enter choice (1-3)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "Starting Mock Foundry Local..." -ForegroundColor Yellow
        Write-Host ""
        Write-Host "This will start TWO processes:" -ForegroundColor Cyan
        Write-Host "  1. Mock Foundry Local (port 8080)"
        Write-Host "  2. Foundry Local Ollama (port 11545)"
        Write-Host ""
        Write-Host "Opening new windows..." -ForegroundColor Yellow
        
        # Start mock server in new window
        Start-Process pwsh -ArgumentList "-NoExit", "-Command", "python examples/mock_foundry_local.py"
        Start-Sleep -Seconds 2
        
        # Start flollama server in new window
        Start-Process pwsh -ArgumentList "-NoExit", "-Command", "flollama serve"
        Start-Sleep -Seconds 3
        
        Write-Host ""
        Write-Host "[OK] Servers started in new windows!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Testing connection..." -ForegroundColor Yellow
        Start-Sleep -Seconds 2
        
        flollama list
        
        Write-Host ""
        Write-Host "Ready! You can now use:" -ForegroundColor Green
        Write-Host "  flollama list"
        Write-Host "  flollama run phi-3-mini"
        Write-Host ""
        Write-Host "Close the new windows to stop the servers." -ForegroundColor Yellow
    }
    
    "2" {
        Write-Host ""
        Write-Host "Starting Foundry Local Ollama..." -ForegroundColor Yellow
        Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Cyan
        Write-Host ""
        flollama serve
    }
    
    default {
        Write-Host "Exiting..." -ForegroundColor Yellow
        exit 0
    }
}
