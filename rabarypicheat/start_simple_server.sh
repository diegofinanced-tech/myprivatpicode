#!/bin/bash

# Simple Raspberry Pi Remote Control Server Startup Script

echo "Starting Simple Raspberry Pi Remote Control Server..."
echo "=================================================="

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install it first."
    exit 1
fi

# Check if required packages are installed
echo "Checking dependencies..."
python3 -c "import cv2, flask, pyautogui, numpy" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Error: Required Python packages are not installed."
    echo "Please run: pip3 install -r simple_requirements.txt"
    exit 1
fi

echo
echo "Simple Pi Remote Control Server"
echo "==============================="
echo
echo "Features:"
echo "- Shows black screen by default (looks broken)"
echo "- Enter password 'yes1' to unlock"
echo "- Smooth mouse movement"
echo "- Runs on http://localhost:36942/"
echo
echo "Starting server..."
echo "Press Ctrl+C to stop"
echo

python3 simple_pi_server.py
