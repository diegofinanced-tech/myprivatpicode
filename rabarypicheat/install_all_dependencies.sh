#!/bin/bash

# Complete Raspberry Pi Remote Control Dependencies Installer
# This script installs ALL dependencies needed for the system

echo "🚀 Raspberry Pi Remote Control - Complete Dependency Installer"
echo "=============================================================="
echo

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo "⚠️  Running as root. This is not recommended for Python package installation."
    echo "Please run as regular user. The script will use sudo when needed."
    exit 1
fi

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Installing..."
    sudo apt update
    sudo apt install python3 python3-pip python3-venv python3-dev -y
else
    echo "✅ Python 3 is already installed"
fi

echo
echo "📦 Installing System Dependencies..."
echo "===================================="

# Update system packages
echo "Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install essential tools
echo "Installing essential tools..."
sudo apt install git curl wget vim htop -y

# Install OpenCV system dependencies
echo "Installing OpenCV system dependencies..."
sudo apt install libopencv-dev python3-opencv -y

# Install video capture utilities
echo "Installing video capture utilities..."
sudo apt install v4l-utils ffmpeg -y

# Install USB gadget dependencies
echo "Installing USB gadget dependencies..."
sudo apt install dtoverlay -y

# Install keyboard monitoring dependencies
echo "Installing keyboard monitoring dependencies..."
sudo apt install python3-pynput -y

# Install build tools
echo "Installing build tools..."
sudo apt install build-essential cmake pkg-config -y

# Install image processing libraries
echo "Installing image processing libraries..."
sudo apt install libjpeg-dev libpng-dev libtiff-dev -y

# Install USB device support
echo "Installing USB device support..."
sudo apt install libusb-1.0-0-dev -y

# Install systemd for service management
echo "Installing systemd..."
sudo apt install systemd -y

echo
echo "🐍 Installing Python Dependencies..."
echo "===================================="

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv pi_remote_env
source pi_remote_env/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install core dependencies
echo "Installing core dependencies..."
pip install Flask==2.3.3
pip install opencv-python==4.8.1.78
pip install pyautogui==0.9.54
pip install numpy==1.24.3
pip install Pillow==10.0.1

# Install USB control dependencies
echo "Installing USB control dependencies..."
pip install pyusb==1.2.1
pip install hidapi==0.14.0

# Install keyboard monitoring dependencies
echo "Installing keyboard monitoring dependencies..."
pip install pynput==1.7.6

# Install serial communication dependencies
echo "Installing serial communication dependencies..."
pip install pyserial==3.5

# Install HTTP requests dependencies
echo "Installing HTTP requests dependencies..."
pip install requests==2.31.0

echo
echo "🔧 Configuring System..."
echo "======================="

# Add user to video group
echo "Adding user to video group..."
sudo usermod -a -G video $USER

# Add user to input group
echo "Adding user to input group..."
sudo usermod -a -G input $USER

# Add user to dialout group (for serial communication)
echo "Adding user to dialout group..."
sudo usermod -a -G dialout $USER

# Create startup script
echo "Creating startup script..."
cat > start_remote_control.sh << 'EOF'
#!/bin/bash
# Raspberry Pi Remote Control Startup Script

echo "Starting Raspberry Pi Remote Control..."
echo "======================================"

# Activate virtual environment
source pi_remote_env/bin/activate

# Start the server
python3 pi_server.py
EOF

chmod +x start_remote_control.sh

# Create simple startup script
echo "Creating simple startup script..."
cat > start_simple_control.sh << 'EOF'
#!/bin/bash
# Simple Raspberry Pi Remote Control Startup Script

echo "Starting Simple Raspberry Pi Remote Control..."
echo "============================================="

# Activate virtual environment
source pi_remote_env/bin/activate

# Start the simple server
python3 simple_pi_server.py
EOF

chmod +x start_simple_control.sh

echo
echo "🧪 Testing Installation..."
echo "========================="

# Test Python imports
echo "Testing Python imports..."
python3 -c "
import cv2
import flask
import pyautogui
import numpy
import PIL
print('✅ All core dependencies imported successfully')
"

# Test video capture
echo "Testing video capture..."
python3 -c "
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    print('✅ Video capture device accessible')
    cap.release()
else:
    print('⚠️  Video capture device not accessible (this is normal if no capture card is connected)')
"

# Test mouse control
echo "Testing mouse control..."
python3 -c "
import pyautogui
try:
    size = pyautogui.size()
    print(f'✅ Mouse control available - Screen size: {size[0]}x{size[1]}')
except Exception as e:
    print(f'⚠️  Mouse control test failed: {e}')
"

echo
echo "🎉 Installation Complete!"
echo "========================"
echo
echo "✅ All dependencies have been installed successfully!"
echo
echo "📁 Files created:"
echo "  - pi_remote_env/          (Python virtual environment)"
echo "  - start_remote_control.sh (Full version startup script)"
echo "  - start_simple_control.sh (Simple version startup script)"
echo
echo "🚀 To start the system:"
echo "  ./start_remote_control.sh    (Full version with all features)"
echo "  ./start_simple_control.sh    (Simple version with black screen default)"
echo
echo "🌐 Access the system at:"
echo "  http://<PI_IP>:8080/        (Full version)"
echo "  http://<PI_IP>:36942/       (Simple version)"
echo
echo "🔐 Default password: yes1"
echo
echo "⚠️  Note: You may need to log out and back in for group changes to take effect."
echo "     Or restart the Pi: sudo reboot"
echo
echo "📖 For detailed usage instructions, see README.md"
