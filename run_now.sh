#!/bin/bash
# ============================================================
# Medical Report Intelligence System - Complete Startup Script
# ============================================================
# This script will:
# 1. Install all required dependencies
# 2. Verify API key configuration
# 3. Start the server
# ============================================================

echo ""
echo "============================================================"
echo "MEDICAL REPORT INTELLIGENCE SYSTEM - STARTUP"
echo "============================================================"
echo ""

# Check Python installation
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.9+ from https://www.python.org"
    exit 1
fi
echo "✓ Python is installed"

# Check if .env file exists
echo ""
echo "Checking configuration..."
if [ ! -f .env ]; then
    echo "ERROR: .env file not found!"
    echo "Creating .env file..."
    cat > .env << 'EOF'
OPENAI_API_KEY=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
FLASK_ENV=development
DEBUG=true
EOF
    echo "✓ .env file created with API key"
else
    echo "✓ .env file exists"
fi

# Install dependencies
echo ""
echo "Installing dependencies..."
pip3 install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo "✓ Dependencies installed"

# Verify imports work
echo ""
echo "Verifying system modules..."
python3 -c "import sys; sys.path.insert(0, 'backend'); from app import app; print('✓ All modules loaded successfully')" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "WARNING: Some modules may not be available"
    echo "Attempting to continue..."
fi

# Start the server
echo ""
echo "============================================================"
echo "STARTING SERVER..."
echo "============================================================"
echo ""
echo "✓ Server starting on http://localhost:5000"
echo "✓ Open this URL in your browser to access the system"
echo "✓ Press Ctrl+C to stop the server"
echo ""
echo "============================================================"
echo ""

python3 run_global.py
