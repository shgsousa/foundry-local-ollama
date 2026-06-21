@echo off
REM Quick start script for Windows

echo ========================================
echo Foundry Local Ollama - Quick Start
echo ========================================
echo.

REM Check if server is running
curl -s http://127.0.0.1:11434/health >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] Server is already running!
    echo.
    goto :test
)

echo [INFO] Server is not running.
echo.
echo Starting server...
echo Press Ctrl+C to stop the server
echo.

REM Start server
python -m foundry_local_ollama
goto :end

:test
echo Testing server...
echo.
flollama list
echo.
echo Server is ready! Try:
echo   flollama list
echo   flollama run phi-3-mini
echo.

:end
