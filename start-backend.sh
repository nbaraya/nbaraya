#!/bin/bash

echo "🚀 Starting AI Video Editor Backend..."
echo ""

# Check if .env exists
if [ ! -f "backend/.env" ]; then
    echo "❌ ERROR: backend/.env file not found!"
    echo "   Please copy backend/.env.example to backend/.env and add your API keys"
    echo ""
    echo "   Run: cp backend/.env.example backend/.env"
    echo "   Then edit backend/.env with your API keys"
    exit 1
fi

# Check if API keys are set
if grep -q "your_assemblyai_api_key_here" backend/.env || grep -q "your_openai_api_key_here" backend/.env; then
    echo "⚠️  WARNING: Please update backend/.env with your actual API keys!"
    echo ""
    echo "   Get your API keys from:"
    echo "   - AssemblyAI: https://www.assemblyai.com"
    echo "   - OpenAI: https://platform.openai.com"
    echo ""
    read -p "   Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Start the backend
cd backend
echo "✓ Starting FastAPI server on http://localhost:8000"
echo ""
python main.py
