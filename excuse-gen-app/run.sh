#!/bin/bash

# Run script for Excuse Email Draft Tool
# This script starts the FastAPI development server

echo "=========================================="
echo "Starting Excuse Email Draft Tool"
echo "=========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo ""
    echo "Please run the setup script first:"
    echo "  ./setup.sh"
    echo ""
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo ""
    echo "Please run the setup script first:"
    echo "  ./setup.sh"
    echo ""
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "❌ Dependencies not installed!"
    echo ""
    echo "Please run the setup script first:"
    echo "  ./setup.sh"
    echo ""
    deactivate
    exit 1
fi

echo "Starting server on http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the server
python -m uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload

