#!/bin/bash

# Setup Raspberry Pi as USB HID Mouse Gadget
# This allows the Pi to appear as a USB mouse to the Windows PC

echo "Setting up Raspberry Pi as USB HID Mouse Gadget..."
echo "================================================="

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "This script must be run as root (use sudo)"
    exit 1
fi

# Enable USB gadget modules
echo "Enabling USB gadget modules..."
modprobe libcomposite
modprobe usb_f_hid
modprobe g_hid

# Create gadget directory
GADGET_DIR="/sys/kernel/config/usb_gadget/mouse"
mkdir -p "$GADGET_DIR"
cd "$GADGET_DIR"

# Set USB device properties
echo "0x1d6b" > idVendor  # Linux Foundation
echo "0x0104" > idProduct # Multifunction Composite Gadget
echo "0x0100" > bcdDevice # Version 1.0.0
echo "0x0200" > bcdUSB    # USB 2.0

# Set device strings
mkdir -p strings/0x409
echo "fedcba9876543210" > strings/0x409/serialnumber
echo "Raspberry Pi Foundation" > strings/0x409/manufacturer
echo "Pi Mouse" > strings/0x409/product

# Create HID function
mkdir -p functions/hid.usb0
echo "1" > functions/hid.usb0/protocol
echo "1" > functions/hid.usb0/subclass
echo "8" > functions/hid.usb0/report_length

# HID mouse report descriptor
cat > functions/hid.usb0/report_desc << 'EOF'
0x05, 0x01,        // Usage Page (Generic Desktop Ctrls)
0x09, 0x02,        // Usage (Mouse)
0xA1, 0x01,        // Collection (Application)
0x09, 0x01,        //   Usage (Pointer)
0xA1, 0x00,        //   Collection (Physical)
0x05, 0x09,        //     Usage Page (Button)
0x19, 0x01,        //     Usage Minimum (0x01)
0x29, 0x03,        //     Usage Maximum (0x03)
0x15, 0x00,        //     Logical Minimum (0)
0x25, 0x01,        //     Logical Maximum (1)
0x95, 0x03,        //     Report Count (3)
0x75, 0x01,        //     Report Size (1)
0x81, 0x02,        //     Input (Data,Var,Abs,No Wrap,Linear,Preferred State,No Null Position)
0x95, 0x01,        //     Report Count (1)
0x75, 0x05,        //     Report Size (5)
0x81, 0x01,        //     Input (Const,Array,Abs,No Wrap,Linear,Preferred State,No Null Position)
0x05, 0x01,        //     Usage Page (Generic Desktop Ctrls)
0x09, 0x30,        //     Usage (X)
0x09, 0x31,        //     Usage (Y)
0x09, 0x38,        //     Usage (Wheel)
0x15, 0x81,        //     Logical Minimum (-127)
0x25, 0x7F,        //     Logical Maximum (127)
0x75, 0x08,        //     Report Size (8)
0x95, 0x03,        //     Report Count (3)
0x81, 0x06,        //     Input (Data,Var,Rel,No Wrap,Linear,Preferred State,No Null Position)
0xC0,              //   End Collection
0xC0,              // End Collection
EOF

# Create configuration
mkdir -p configs/c.1
mkdir -p configs/c.1/strings/0x409
echo "0x80" > configs/c.1/bmAttributes
echo "500" > configs/c.1/MaxPower
echo "Pi Mouse Config" > configs/c.1/strings/0x409/configuration

# Link function to configuration
ln -s functions/hid.usb0 configs/c.1/

# Enable the gadget
echo "Enabling USB gadget..."
echo "$(ls /sys/class/udc | head -1)" > UDC

echo "USB HID Mouse Gadget enabled!"
echo "The Pi should now appear as a USB mouse to the Windows PC"
echo
echo "To disable: echo '' > UDC"
echo "To re-enable: echo '$(ls /sys/class/udc | head -1)' > UDC"

