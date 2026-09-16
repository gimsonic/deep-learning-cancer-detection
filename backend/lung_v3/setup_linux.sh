#!/bin/bash

# Navigate to the script's directory
cd "$(dirname "$0")"

echo "Setting up Lung V3 environment..."

# Check if python3 is available
if ! command -v python3 &> /dev/null; then
    echo "python3 could not be found. Please install Python 3."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -f ".venv/bin/python" ]; then
    echo "Creating virtual environment in .venv..."
    python3 -m venv .venv
    if [ $? -ne 0 ]; then
        echo "Failed to create virtual environment."
        exit 1
    fi
fi

# Activate and install requirements
echo "Installing dependencies..."
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r runtime/requirements.txt
if [ $? -ne 0 ]; then
    echo "Failed to install dependencies."
    exit 1
fi

# Verify samples
echo "Running sample verification..."
./.venv/bin/python -B runtime/verify_samples.py
if [ $? -ne 0 ]; then
    echo "Lung V3 setup failed during verification."
    exit 1
fi

echo "Lung V3 setup and sample checks passed! You can start the main backend normally."
exit 0
