@echo off
REM ============================================================
REM Medical Report Intelligence System - Complete Startup Script
REM ============================================================
REM This script will:
REM 1. Install all required dependencies
REM 2. Verify API key configuration
REM 3. Start the server
REM ============================================================

setlocal enabledelayedexpansion

echo.
echo ============================================================
echo MEDICAL REPORT INTELLIGENCE SYSTEM - STARTUP
echo ============================================================
echo.

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://www.python.org
    pause
    exit /b 1
)
echo ✓ Python is installed

REM Check if .env file exists
echo.
echo Checking configuration...
if not exist .env (
    echo ERROR: .env file not found!
    echo Creating .env file...
    echo OPENAI_API_KEY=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 > .env
    echo FLASK_ENV=development >> .env
    echo DEBUG=true >> .env
    echo ✓ .env file created with API key
) else (
    echo ✓ .env file exists
)

REM Install dependencies
echo.
echo Installing dependencies...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo ✓ Dependencies installed

REM Verify imports work
echo.
echo Verifying system modules...
python -c "import sys; sys.path.insert(0, 'backend'); from app import app; print('✓ All modules loaded successfully')" 2>nul
if errorlevel 1 (
    echo WARNING: Some modules may not be available
    echo Attempting to continue...
)

REM Start the server
echo.
echo ============================================================
echo STARTING SERVER...
echo ============================================================
echo.
echo ✓ Server starting on http://localhost:5000
echo ✓ Open this URL in your browser to access the system
echo ✓ Press Ctrl+C to stop the server
echo.
echo ============================================================
echo.

python run_global.py

pause
