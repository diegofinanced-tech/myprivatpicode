#!/bin/bash

# Raspberry Pi Remote Control Server Startup Script

echo "Starting Raspberry Pi Remote Control Server..."
echo "=============================================="

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo "Warning: Running as root. Consider running as regular user for security."
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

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
    echo "Please run: pip3 install -r requirements.txt"
    exit 1
fi

# Check if video device exists
if [ ! -e /dev/video0 ]; then
    echo "Warning: /dev/video0 not found. HDMI capture card may not be connected."
    echo "Available video devices:"
    ls /dev/video* 2>/dev/null || echo "None found"
    echo
fi

# Check if we can access the video device
if [ -e /dev/video0 ]; then
    if [ ! -r /dev/video0 ]; then
        echo "Warning: Cannot read /dev/video0. You may need to:"
        echo "  sudo usermod -a -G video $USER"
        echo "  Then log out and back in"
        echo
    fi
fi

# Get the Pi's IP address
PI_IP=$(hostname -I | awk '{print $1}')
echo "Raspberry Pi IP: $PI_IP"
echo "Web interface will be available at: http://$PI_IP:8080"
echo

# Start the server
echo "Starting server..."
echo "Press Ctrl+C to stop"
echo

python3 pi_server.py
