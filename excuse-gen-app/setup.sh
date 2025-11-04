#!/bin/bash

# Setup script for Excuse Email Draft Tool
# This script helps set up the local development environment

echo "=========================================="
echo "Excuse Email Draft Tool - Setup Script"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi
echo "✅ Python 3 is installed"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Failed to create virtual environment"
        exit 1
    fi
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Activate virtual environment and install dependencies
echo "Installing Python dependencies in virtual environment..."
source venv/bin/activate

# Try to upgrade pip
pip install --upgrade pip 2>/dev/null || pip install --upgrade pip --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org

# Install dependencies (try with and without SSL verification workaround)
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "⚠️  SSL certificate issue detected. Retrying with trusted hosts..."
    pip install -r requirements.txt --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install dependencies"
        echo ""
        echo "To fix SSL certificate issues on macOS, try:"
        echo "1. Run: /Applications/Python\ 3.13/Install\ Certificates.command"
        echo "2. Or install certificates via Homebrew: brew install ca-certificates"
        deactivate
        exit 1
    fi
fi
echo "✅ Dependencies installed successfully"
echo ""

# Check for .env file
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo ""
    echo "=========================================="
    echo "⚠️  IMPORTANT: Configure your .env file"
    echo "=========================================="
    echo ""
    echo "Please edit the .env file and add your:"
    echo "1. DATABRICKS_API_TOKEN (your Personal Access Token)"
    echo "2. DATABRICKS_ENDPOINT_URL (your Model Serving endpoint)"
    echo ""
    echo "Once configured, run:"
    echo "  ./run.sh"
    echo ""
    echo "Or manually:"
    echo "  source venv/bin/activate"
    echo "  python -m uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload"
    echo ""
else
    echo "✅ .env file exists"
    echo ""
    echo "=========================================="
    echo "✅ Setup Complete!"
    echo "=========================================="
    echo ""
    echo "Virtual environment created at: ./venv"
    echo ""
    echo "To start the application, run:"
    echo "  ./run.sh"
    echo ""
    echo "Or manually:"
    echo "  source venv/bin/activate"
    echo "  python -m uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload"
    echo ""
    echo "Then open your browser to:"
    echo "  http://localhost:8000"
    echo ""
fi

