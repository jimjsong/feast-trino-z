#!/bin/bash

# Setup script for feast-trino development environment

echo "Setting up Python virtual environment for feast-trino..."

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing requirements..."
pip install -r requirements.txt

# Install project in development mode
echo "Installing feast-trino in development mode..."
pip install -e .

echo "Environment setup complete!"
echo ""
echo "To activate the environment, run:"
echo "source venv/bin/activate"
echo ""
echo "To deactivate, run:"
echo "deactivate"