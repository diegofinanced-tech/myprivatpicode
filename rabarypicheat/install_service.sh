#!/bin/bash

# Install Raspberry Pi Remote Control as a systemd service

echo "Installing Raspberry Pi Remote Control Service..."
echo "================================================"

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "This script must be run as root (use sudo)"
    exit 1
fi

# Get the current directory
CURRENT_DIR=$(pwd)
echo "Installing service from: $CURRENT_DIR"

# Copy service file
cp pi-remote-control.service /etc/systemd/system/

# Update service file with correct path
sed -i "s|/home/pi/rabarypicheat|$CURRENT_DIR|g" /etc/systemd/system/pi-remote-control.service

# Reload systemd
systemctl daemon-reload

# Enable the service
systemctl enable pi-remote-control.service

echo "Service installed successfully!"
echo
echo "To start the service:"
echo "  sudo systemctl start pi-remote-control"
echo
echo "To stop the service:"
echo "  sudo systemctl stop pi-remote-control"
echo
echo "To check status:"
echo "  sudo systemctl status pi-remote-control"
echo
echo "To view logs:"
echo "  sudo journalctl -u pi-remote-control -f"
echo
echo "To uninstall:"
echo "  sudo systemctl stop pi-remote-control"
echo "  sudo systemctl disable pi-remote-control"
echo "  sudo rm /etc/systemd/system/pi-remote-control.service"
echo "  sudo systemctl daemon-reload"
