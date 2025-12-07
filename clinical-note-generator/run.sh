#!/bin/bash

# Clinical Note Generator - Startup Script

echo "=================================="
echo "Clinical Note Generator v0.1.0"
echo "=================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "⚠ Virtual environment not found. Creating one..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if requirements are installed
if [ ! -f "venv/.requirements_installed" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    touch venv/.requirements_installed
    echo "✓ Dependencies installed"
else
    echo "✓ Dependencies already installed"
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠ Warning: .env file not found!"
    echo "  Copy .env.example to .env and configure your AWS credentials"
    echo "  cp .env.example .env"
    echo ""
    echo "  The application will still run but LLM features may not work."
    echo ""
fi

echo ""
echo "Starting Clinical Note Generator..."
echo "API will be available at: http://localhost:8000"
echo "API docs available at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run the application
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
