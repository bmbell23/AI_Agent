#!/bin/bash
# Installation script for AI Agent

set -e  # Exit on error

echo "================================"
echo "AI Agent Installation"
echo "================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Check if Python 3.8+
required_version="3.8"
if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
    echo "Error: Python 3.8 or higher is required"
    exit 1
fi

echo "✓ Python version OK"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists"
else
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✓ pip upgraded"
echo ""

# Install package
echo "Installing AI Agent..."
pip install -e . > /dev/null 2>&1
echo "✓ AI Agent installed"
echo ""

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file and add your Gmail credentials"
    echo "   Generate App Password at: https://myaccount.google.com/apppasswords"
else
    echo ".env file already exists"
fi
echo ""

# Create directories
echo "Creating directories..."
mkdir -p config data logs
echo "✓ Directories created"
echo ""

# Initialize configuration
echo "Initializing configuration..."
if [ ! -f "config/config.yaml" ]; then
    ai-agent config init --non-interactive 2>/dev/null || true
    echo "✓ Configuration initialized"
else
    echo "Configuration already exists"
fi
echo ""

echo "================================"
echo "Installation Complete!"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your Gmail credentials"
echo "2. Run: source venv/bin/activate"
echo "3. Run: ai-agent config init"
echo "4. Run: ai-agent email test"
echo ""
echo "For detailed instructions, see GETTING_STARTED.md"
echo ""

