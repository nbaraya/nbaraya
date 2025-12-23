#!/bin/bash

echo "🔍 AI Video Editor MVP - Diagnostic Report"
echo "=========================================="
echo ""

# Check Python
echo "✓ Checking Python..."
python3 --version || echo "❌ Python not found"
echo ""

# Check Node
echo "✓ Checking Node.js..."
node --version || echo "❌ Node.js not found"
npm --version || echo "❌ npm not found"
echo ""

# Check FFmpeg
echo "✓ Checking FFmpeg..."
if command -v ffmpeg &> /dev/null; then
    ffmpeg -version | head -n 1
else
    echo "❌ FFmpeg NOT INSTALLED (REQUIRED!)"
    echo "   Install with: apt-get install ffmpeg"
fi
echo ""

# Check backend files
echo "✓ Checking backend files..."
if [ -f "backend/main.py" ]; then
    echo "   ✓ main.py exists"
else
    echo "   ❌ main.py missing"
fi

if [ -f "backend/requirements.txt" ]; then
    echo "   ✓ requirements.txt exists"
else
    echo "   ❌ requirements.txt missing"
fi

if [ -f "backend/.env" ]; then
    echo "   ✓ .env exists"
else
    echo "   ⚠️  .env NOT FOUND (needs to be created from .env.example)"
fi
echo ""

# Check frontend files
echo "✓ Checking frontend files..."
if [ -f "frontend/package.json" ]; then
    echo "   ✓ package.json exists"
else
    echo "   ❌ package.json missing"
fi

if [ -d "frontend/node_modules" ]; then
    echo "   ✓ node_modules exists"
else
    echo "   ⚠️  node_modules NOT FOUND (run: npm install)"
fi
echo ""

# Check if ports are available
echo "✓ Checking ports..."
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "   ⚠️  Port 8000 is already in use"
else
    echo "   ✓ Port 8000 is available"
fi

if lsof -Pi :5173 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "   ⚠️  Port 5173 is already in use"
else
    echo "   ✓ Port 5173 is available"
fi
echo ""

echo "=========================================="
echo "Diagnostic complete!"
