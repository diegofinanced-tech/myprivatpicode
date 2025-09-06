# 🚀 Quick Start Guide - Download, Unzip, and Play!

This is a complete "download, unzip, and play" package for the Raspberry Pi Remote Control system.

## 📦 What's Included

- **Complete source code** for all versions
- **All dependencies** pre-configured
- **Installation scripts** for easy setup
- **Startup scripts** for one-click launching
- **Comprehensive documentation**

## 🎯 Choose Your Version

### Option 1: Full Version (Recommended)
- Complete web interface with all features
- Password protection and session management
- Mouse movement settings and configuration
- Real-time status monitoring
- Runs on port 8080

### Option 2: Simple Version
- Black screen by default (looks broken)
- Password protection only
- Minimal interface
- Runs on port 36942

## 🖥️ For Raspberry Pi (Linux)

### Step 1: Download and Extract
```bash
# Download the package (if you have it as a zip file)
unzip rabarypicheat.zip
cd rabarypicheat

# Or if you have the files directly
cd rabarypicheat
```

### Step 2: Install Everything
```bash
# Make installation script executable
chmod +x install_all_dependencies.sh

# Run the complete installer
./install_all_dependencies.sh
```

**That's it!** The installer will:
- Install all system dependencies
- Install all Python packages
- Configure permissions
- Create startup scripts
- Test the installation

### Step 3: Start the System
```bash
# For full version (recommended)
./start_remote_control.sh

# For simple version (stealth mode)
./start_simple_control.sh
```

### Step 4: Access the System
1. **Find your Pi's IP address:**
   ```bash
   hostname -I
   ```

2. **Open a web browser** on any device on your network
3. **Navigate to:**
   - Full version: `http://<PI_IP>:8080/`
   - Simple version: `http://<PI_IP>:36942/`

4. **Enter password:** `yes1`

## 🖥️ For Windows PC

### Step 1: Download and Extract
```bash
# Extract the zip file
# Navigate to the extracted folder
cd rabarypicheat
```

### Step 2: Install Dependencies
```bash
# Run the Windows installer
install_all_dependencies.bat
```

**That's it!** The installer will:
- Install all Python packages
- Create startup scripts
- Test the installation

### Step 3: Start the System
```bash
# For full version
start_remote_control.bat

# For simple version
start_simple_control.bat
```

### Step 4: Access the System
1. **Open a web browser**
2. **Navigate to:**
   - Full version: `http://localhost:8080/`
   - Simple version: `http://localhost:36942/`

3. **Enter password:** `yes1`

## 🔧 Hardware Setup

### For Raspberry Pi:
1. **Connect HDMI capture card** to Pi's USB port
2. **Connect Windows PC** to capture card via HDMI
3. **Connect Pi to Windows PC** via USB (for mouse control)
4. **Connect to network** (WiFi or Ethernet)

### For Windows PC:
1. **No additional software needed** (Pi handles everything)
2. **Ensure HDMI output** is connected to capture card
3. **Keep screen unlocked** (Pi can't control locked screens)

## 🎮 How to Use

1. **Start the system** using the startup scripts
2. **Open web browser** on any device (phone, tablet, laptop)
3. **Navigate to the IP address** shown in the startup message
4. **Enter password "yes1"** to unlock
5. **Click anywhere on the video** to control the Windows PC
6. **Mouse moves smoothly** from current position to clicked location

## ⚙️ Configuration

### Mouse Movement Settings (Full Version Only)
1. Click "🖱️ Mouse Settings" button
2. Adjust sliders:
   - **Duration**: How fast mouse moves (0.1s - 2.0s)
   - **Steps**: How smooth the movement (5 - 100 steps)
   - **Min Distance**: Minimum distance for smooth movement
3. Click "💾 Save Settings"

### Security Settings
- **Change password**: Edit `UNLOCK_PASSWORD` in the Python files
- **Auto-lock timeout**: Edit `UNLOCK_TIMEOUT` in the Python files
- **Port settings**: Edit the port numbers in the Python files

## 🔧 Troubleshooting

### If Video Doesn't Show:
1. Check HDMI capture card connections
2. Ensure Windows PC is outputting to the capture card
3. Try different USB ports on the Pi
4. Check if `/dev/video0` exists: `ls /dev/video*`

### If Mouse Doesn't Work:
1. Check USB connection between Pi and Windows PC
2. Ensure Windows PC screen is not locked
3. Try different USB ports
4. Check permissions: `groups $USER`

### If Can't Access Web Interface:
1. Check Pi's IP address: `hostname -I`
2. Ensure firewall allows the port
3. Try different port numbers
4. Check if server is running: `ps aux | grep python`

## 📁 File Structure

```
rabarypicheat/
├── pi_server.py                    # Full version server
├── simple_pi_server.py             # Simple version server
├── requirements_complete.txt       # All Python dependencies
├── install_all_dependencies.sh     # Linux installer
├── install_all_dependencies.bat    # Windows installer
├── start_remote_control.sh         # Linux full version startup
├── start_simple_control.sh         # Linux simple version startup
├── start_remote_control.bat        # Windows full version startup
├── start_simple_control.bat        # Windows simple version startup
├── templates/                      # Web interface templates
├── usb_mouse_controller.py         # USB mouse control
├── serial_mouse_controller.py      # Serial mouse control
├── windows_mouse_receiver.py       # Windows PC receiver
├── keyboard_monitor.py             # Keyboard monitoring
├── test_setup.py                   # Setup verification
├── setup_usb_gadget.sh             # USB gadget setup
└── README.md                       # Complete documentation
```

## 🆘 Need Help?

1. **Check README.md** for detailed documentation
2. **Run test_setup.py** to verify installation
3. **Check system logs** for error messages
4. **Verify hardware connections**
5. **Try different USB ports**

## ⚠️ Important Notes

- **Default password is "yes1"** - change it for security
- **System starts locked** - enter password to unlock
- **Mouse moves smoothly** - not instant teleportation
- **Works on local network** - not accessible from internet by default
- **Pi controls Windows PC** - use responsibly

---

**🎉 Enjoy your new remote control system!** 

This package includes everything you need for a complete "download, unzip, and play" experience. No complex setup required - just run the installer and start controlling!
