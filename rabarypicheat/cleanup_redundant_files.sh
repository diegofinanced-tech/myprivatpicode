#!/bin/bash

# Cleanup Redundant Files Script
# Removes duplicate, outdated, and unnecessary files

echo "🧹 Cleaning up redundant files..."
echo "================================="

# Remove duplicate/outdated files
echo "Removing duplicate template files..."
rm -f templates/lolhtmlpihack.html

echo "Removing development artifacts..."
rm -f CURSOR_PROMPT.txt

echo "Removing redundant setup scripts..."
rm -f setup_mouse_control.sh

echo "Removing old startup scripts..."
rm -f start_server.sh
rm -f start_server.bat
rm -f start_simple_server.sh
rm -f start_simple_server.bat

echo "Removing redundant requirements files..."
rm -f requirements.txt
rm -f simple_requirements.txt

echo "✅ Cleanup complete!"
echo
echo "📁 Remaining files:"
echo "  - pi_server.py                    (Main server)"
echo "  - simple_pi_server.py             (Simple server)"
echo "  - requirements_complete.txt       (All dependencies)"
echo "  - install_all_dependencies.sh     (Linux installer)"
echo "  - install_all_dependencies.bat    (Windows installer)"
echo "  - start_remote_control.sh         (Linux startup)"
echo "  - start_simple_control.sh         (Linux simple startup)"
echo "  - start_remote_control.bat        (Windows startup)"
echo "  - start_simple_control.bat        (Windows simple startup)"
echo "  - templates/                      (Web interfaces)"
echo "  - usb_mouse_controller.py         (USB mouse control)"
echo "  - serial_mouse_controller.py      (Serial mouse control)"
echo "  - windows_mouse_receiver.py       (Windows receiver)"
echo "  - keyboard_monitor.py             (Keyboard monitoring)"
echo "  - test_setup.py                   (Setup verification)"
echo "  - setup_usb_gadget.sh             (USB gadget setup)"
echo "  - README.md                       (Documentation)"
echo "  - QUICK_START.md                  (Quick start guide)"
echo "  - INSTALL_INSTRUCTIONS.md         (Install instructions)"
echo
echo "🎉 Project is now clean and organized!"
