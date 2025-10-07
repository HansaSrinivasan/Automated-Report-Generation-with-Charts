#!/bin/bash

echo "Setting up Automated Report Generation System..."
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed or not in PATH."
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "Python found. Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo
echo "Setup completed successfully!"
echo
echo "To start the application, run:"
echo "  source venv/bin/activate"
echo "  streamlit run app.py"
echo

