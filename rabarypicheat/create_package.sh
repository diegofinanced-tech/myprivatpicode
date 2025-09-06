#!/bin/bash

# Create Complete Package Script
# This script creates a complete "download, unzip, and play" package

echo "📦 Creating Complete Raspberry Pi Remote Control Package..."
echo "========================================================="

# Create package directory
PACKAGE_DIR="pi_remote_control_complete"
mkdir -p "$PACKAGE_DIR"

echo "📁 Copying files to package directory..."

# Copy all Python files
cp *.py "$PACKAGE_DIR/"

# Copy requirements files
cp requirements*.txt "$PACKAGE_DIR/"

# Copy installation scripts
cp install_all_dependencies.* "$PACKAGE_DIR/"

# Copy startup scripts
cp start_*.sh "$PACKAGE_DIR/"
cp start_*.bat "$PACKAGE_DIR/"

# Copy templates directory
cp -r templates "$PACKAGE_DIR/"

# Copy documentation
cp README.md "$PACKAGE_DIR/"
cp QUICK_START.md "$PACKAGE_DIR/"

# Copy other important files
cp *.service "$PACKAGE_DIR/" 2>/dev/null || true
cp *.md "$PACKAGE_DIR/" 2>/dev/null || true

echo "📝 Creating package README..."

# Create package-specific README
cat > "$PACKAGE_DIR/PACKAGE_README.md" << 'EOF'
# 🚀 Raspberry Pi Remote Control - Complete Package

This is a complete "download, unzip, and play" package for the Raspberry Pi Remote Control system.

## 🎯 What's Included

- ✅ Complete source code for all versions
- ✅ All dependencies pre-configured
- ✅ Installation scripts for easy setup
- ✅ Startup scripts for one-click launching
- ✅ Comprehensive documentation
- ✅ Web interface templates
- ✅ USB and serial mouse controllers
- ✅ Windows PC receiver software

## 🚀 Quick Start

### For Raspberry Pi (Linux):
1. Extract this package
2. Run: `./install_all_dependencies.sh`
3. Run: `./start_remote_control.sh`
4. Open browser to: `http://<PI_IP>:8080/`
5. Enter password: `yes1`

### For Windows PC:
1. Extract this package
2. Run: `install_all_dependencies.bat`
3. Run: `start_remote_control.bat`
4. Open browser to: `http://localhost:8080/`
5. Enter password: `yes1`

## 📖 Documentation

- `QUICK_START.md` - Quick start guide
- `README.md` - Complete documentation
- `PACKAGE_README.md` - This file

## 🔧 Files Included

- `pi_server.py` - Full version server
- `simple_pi_server.py` - Simple version server
- `requirements_complete.txt` - All dependencies
- `install_all_dependencies.sh` - Linux installer
- `install_all_dependencies.bat` - Windows installer
- `start_remote_control.sh` - Linux startup script
- `start_remote_control.bat` - Windows startup script
- `templates/` - Web interface files
- `usb_mouse_controller.py` - USB mouse control
- `serial_mouse_controller.py` - Serial mouse control
- `windows_mouse_receiver.py` - Windows PC receiver
- `keyboard_monitor.py` - Keyboard monitoring
- `test_setup.py` - Setup verification

## ⚠️ Important Notes

- Default password is "yes1" - change it for security
- System starts locked - enter password to unlock
- Mouse moves smoothly - not instant teleportation
- Works on local network - not accessible from internet by default
- Pi controls Windows PC - use responsibly

## 🆘 Support

Check README.md for detailed documentation and troubleshooting.

---

**🎉 Enjoy your new remote control system!**
EOF

echo "📦 Creating zip package..."

# Create zip package
zip -r "pi_remote_control_complete.zip" "$PACKAGE_DIR/"

echo "✅ Package created successfully!"
echo
echo "📁 Package contents:"
echo "  - pi_remote_control_complete/     (Package directory)"
echo "  - pi_remote_control_complete.zip  (Zip package)"
echo
echo "🚀 To distribute:"
echo "  - Send the zip file to users"
echo "  - Users extract and run install_all_dependencies.sh"
echo "  - Users run start_remote_control.sh"
echo
echo "📖 Users should read QUICK_START.md for instructions"
