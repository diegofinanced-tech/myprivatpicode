#!/bin/bash

# Setup Mouse Control for Raspberry Pi Remote Control
# Choose between USB Gadget mode or Serial mode

echo "Raspberry Pi Mouse Control Setup"
echo "================================"
echo
echo "This script will help you set up mouse control for the remote control system."
echo "You have two options:"
echo
echo "1. USB Gadget Mode (Recommended)"
echo "   - Pi appears as a USB mouse to Windows PC"
echo "   - No software needed on Windows PC"
echo "   - Requires USB OTG cable"
echo
echo "2. Serial Mode"
echo "   - Uses USB-to-Serial adapter"
echo "   - Requires software on Windows PC"
echo "   - More compatible with older systems"
echo

read -p "Choose option (1 or 2): " choice

case $choice in
    1)
        echo
        echo "Setting up USB Gadget Mode..."
        echo "============================="
        
        # Check if running as root
        if [ "$EUID" -ne 0 ]; then
            echo "USB Gadget setup requires root privileges."
            echo "Please run: sudo ./setup_mouse_control.sh"
            exit 1
        fi
        
        # Run USB gadget setup
        chmod +x setup_usb_gadget.sh
        ./setup_usb_gadget.sh
        
        echo
        echo "USB Gadget setup complete!"
        echo "The Pi should now appear as a USB mouse to the Windows PC."
        echo "You can now start the server with: python3 pi_server.py"
        ;;
        
    2)
        echo
        echo "Setting up Serial Mode..."
        echo "========================"
        
        # Install pyserial
        echo "Installing pyserial..."
        pip3 install pyserial
        
        # Check for serial devices
        echo
        echo "Checking for serial devices..."
        if ls /dev/ttyUSB* 2>/dev/null; then
            echo "Found USB-to-Serial devices:"
            ls -la /dev/ttyUSB*
        elif ls /dev/ttyACM* 2>/dev/null; then
            echo "Found USB-to-Serial devices:"
            ls -la /dev/ttyACM*
        else
            echo "No USB-to-Serial devices found."
            echo "Please connect your USB-to-Serial adapter and try again."
            exit 1
        fi
        
        echo
        echo "Serial mode setup complete!"
        echo "Now you need to:"
        echo "1. Connect the USB-to-Serial adapter to the Windows PC"
        echo "2. Run 'python windows_mouse_receiver.py' on the Windows PC"
        echo "3. Start the Pi server with: python3 pi_server.py"
        ;;
        
    *)
        echo "Invalid choice. Please run the script again and choose 1 or 2."
        exit 1
        ;;
esac

echo
echo "Setup complete! You can now start the remote control server."

