#!/bin/bash

# Medical Report Intelligence System - Startup Script
# Usage: ./start.sh

echo "=================================================="
echo "AI Medical Report Intelligence System"
echo "Hackathon Prototype"
echo "=================================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo ""
echo "Checking Python version..."
python3 --version

# Check if .env file exists
if [ ! -f .env ]; then
    echo ""
    echo "⚠️  .env file not found!"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo "Please edit .env and add your OPENAI_API_KEY"
    echo ""
    read -p "Continue? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Check if dependencies are installed
echo ""
echo "Checking dependencies..."
if ! python3 -c "import flask" 2>/dev/null; then
    echo "Installing dependencies..."
    pip3 install -r requirements.txt
else
    echo "✓ Dependencies already installed"
fi

# Create necessary directories
echo ""
echo "Creating necessary directories..."
mkdir -p chroma_db
mkdir -p logs
mkdir -p data

# Start the backend server
echo ""
echo "=================================================="
echo "Starting Backend Server..."
echo "=================================================="
cd backend
python3 app.py

# Note: Frontend can be accessed by opening index.html in a browser
# Or serve with Python: python3 -m http.server 8000 (in frontend directory)
