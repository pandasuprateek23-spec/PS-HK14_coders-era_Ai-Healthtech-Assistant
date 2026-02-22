@echo off
REM Medical Report Intelligence System - Quick Start
REM Double-click this file to start the system

cd /d "%~dp0"
python backend\start_local.py
pause


echo.
echo Checking Python version...
python --version

REM Check if .env file exists
if not exist .env (
    echo.
    echo WARNING: .env file not found!
    echo Creating .env from .env.example...
    copy .env.example .env
    echo Please edit .env and add your OPENAI_API_KEY
    echo.
    pause
)

REM Check if dependencies are installed
echo.
echo Checking dependencies...
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
) else (
    echo ^✓ Dependencies already installed
)

REM Create necessary directories
echo.
echo Creating necessary directories...
if not exist chroma_db mkdir chroma_db
if not exist logs mkdir logs
if not exist data mkdir data

REM Start the backend server
echo.
echo ==================================================
echo Starting Backend Server...
echo ==================================================
cd backend
python app.py

REM Note: Frontend can be accessed by opening index.html in a browser
REM Or serve with Python: python -m http.server 8000 (in frontend directory)
pause
