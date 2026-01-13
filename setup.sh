#!/bin/bash

# Setup script for Linux/macOS

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

echo "Environment setup complete. Run 'source venv/bin/activate' to activate."