#!/bin/bash
# setup.sh - Environment setup script for Linux/macOS

set -e

echo "================================"
echo "Setting up secure environment..."
echo "================================"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip, setuptools, wheel
echo "Upgrading pip and build tools..."
pip install --upgrade pip setuptools wheel

# Install dependencies
echo "Installing dependencies from requirements.txt..."
pip install -r requirements.txt

# Create logs directory
mkdir -p logs

echo "================================"
echo "Setup complete!"
echo "Environment ready. To activate:"
echo "  source venv/bin/activate"
echo "================================"
