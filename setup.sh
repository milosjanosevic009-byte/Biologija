#!/usr/bin/env bash
# Setup and launch script for Biology Search app on Linux
set -e

cd "$(dirname "$0")"

# Install system dependencies if needed
if ! command -v python3 &>/dev/null; then
    echo "Python3 not found. Installing..."
    if command -v apt-get &>/dev/null; then
        sudo apt-get update && sudo apt-get install -y python3 python3-pip python3-venv
    elif command -v dnf &>/dev/null; then
        sudo dnf install -y python3 python3-pip
    elif command -v pacman &>/dev/null; then
        sudo pacman -S --noconfirm python python-pip
    else
        echo "Could not detect package manager. Please install python3 and python3-venv manually."
        exit 1
    fi
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Run the app
echo ""
echo "========================================="
echo "  Biology Search is starting..."
echo "  Open http://localhost:5000"
echo "========================================="
echo ""
python3 app.py
