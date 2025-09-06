# Raspberry Pi Remote Control Server

A comprehensive Python application that transforms a Raspberry Pi into a powerful remote control system for Windows computers. The Pi acts as a secure middleman between a Windows PC (connected via HDMI and USB) and remote clients, providing real-time video streaming and mouse control capabilities.

## 🎯 What This System Does

This system allows you to **remotely control a Windows computer** from any device on your network (phone, tablet, laptop, etc.) by:

1. **Capturing the Windows PC's screen** via HDMI capture card
2. **Streaming the video** over your local network in real-time
3. **Converting your clicks** on the remote device into actual mouse clicks on the Windows PC
4. **Providing security** through password protection and session management

### Real-World Use Cases:
- **Remote Desktop Access**: Control your Windows PC from anywhere in your house
- **Gaming**: Play PC games from your phone or tablet
- **Work from Home**: Access your work computer from different rooms
- **Media Control**: Control media players, streaming services, etc.
- **System Administration**: Manage servers or workstations remotely
- **Stealth Monitoring**: Discreetly monitor and control systems

## ✨ Features

### Core Functionality
- **Real-time Video Streaming**: Captures HDMI input and streams via MJPEG over HTTP
- **Remote Mouse Control**: Click anywhere on the video to control the Windows PC
- **Coordinate Mapping**: Automatically maps browser coordinates to Windows PC resolution
- **Smooth Mouse Movement**: Mouse drags naturally instead of teleporting
- **Low Latency**: Optimized for minimal delay between click and action

### Security Features
- **🔐 Password Protection**: System is locked by default - type "yes1" to unlock
- **Stealth Mode**: Shows black screen to unauthorized users (looks broken)
- **Session Management**: Stays unlocked until manually locked or timeout
- **Multiple Unlock Methods**: Unlock via web interface or by typing on the computer
- **Auto-lock**: System automatically locks after 5 minutes of inactivity

### User Interface
- **Modern Web Interface**: Beautiful, responsive web interface with real-time status
- **Mobile Friendly**: Works on phones, tablets, and computers
- **Visual Feedback**: Click animations and status indicators
- **Configurable Settings**: Adjust mouse movement speed and behavior
- **Real-time Status**: Live monitoring of system state and connection

## 🔧 Hardware Requirements

### Essential Components
- **Raspberry Pi** (3B+ or newer recommended for better performance)
- **HDMI Capture Card** (USB 3.0 recommended for better performance)
- **Windows PC** connected via HDMI and USB
- **Network connection** for remote access

### Mouse Control Options (Choose One)
- **Option A: USB Gadget Mode** (Recommended)
  - USB OTG cable to connect Pi to Windows PC
  - Pi appears as a USB mouse device
  - No additional software needed on Windows PC
  
- **Option B: USB-to-Serial Adapter**
  - USB-to-Serial adapter between Pi and Windows PC
  - Requires Windows software to receive commands
  - More compatible with older systems

### Recommended Hardware Specifications
- **Raspberry Pi 4B** (4GB+ RAM) for best performance
- **USB 3.0 HDMI Capture Card** (Elgato, AVerMedia, or similar)
- **High-speed microSD card** (32GB+, Class 10)
- **Stable power supply** (official Pi power adapter recommended)
- **Ethernet connection** (WiFi works but Ethernet is more stable)

## 📦 Installation

### Step 1: Prepare Raspberry Pi OS

1. **Flash Raspberry Pi OS** to microSD card using Raspberry Pi Imager
2. **Enable SSH** and **WiFi** (or connect Ethernet)
3. **Boot the Pi** and connect via SSH or directly

### Step 2: Update System and Install Dependencies

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install essential tools
sudo apt install git curl wget vim -y

# Install Python and pip
sudo apt install python3 python3-pip python3-venv -y

# Install system dependencies for OpenCV
sudo apt install libopencv-dev python3-opencv -y

# Install video capture utilities
sudo apt install v4l-utils ffmpeg -y

# Install USB gadget dependencies (for mouse control)
sudo apt install dtoverlay -y

# Install keyboard monitoring dependencies
sudo apt install python3-pynput -y
```

### Step 3: Install Python Packages

```bash
# Create virtual environment (recommended)
python3 -m venv pi_remote_env
source pi_remote_env/bin/activate

# Install required packages
pip3 install -r requirements.txt

# Or install individually:
pip3 install Flask==2.3.3
pip3 install opencv-python==4.8.1.78
pip3 install pyautogui==0.9.54
pip3 install numpy==1.24.3
pip3 install Pillow==10.0.1
pip3 install pynput==1.7.6
```

### Step 4: Configure Video Capture Device

```bash
# Check if your HDMI capture card is detected
ls /dev/video*

# You should see something like /dev/video0
# If not, check dmesg for USB device detection
dmesg | grep -i video

# Test video capture
v4l2-ctl --list-devices

# Set proper permissions (for non-root execution)
sudo usermod -a -G video $USER

# Test video capture with a simple command
ffplay /dev/video0
# Press 'q' to quit the video preview
```

**Troubleshooting Video Issues:**
- If no `/dev/video*` devices appear, check USB connections
- Try different USB ports (USB 3.0 ports work best)
- Some capture cards need specific drivers
- Check `dmesg | tail` for error messages

### Step 5: Configure Mouse Control

You have two options for mouse control:

#### Option A: USB Gadget Mode (Recommended)
```bash
# Make setup script executable
chmod +x setup_usb_gadget.sh

# Enable USB gadget mode
sudo ./setup_usb_gadget.sh

# The Pi will now appear as a USB mouse to the Windows PC
# No additional software needed on Windows PC
```

**What this does:**
- Configures the Pi as a USB HID mouse device
- Windows PC sees it as a regular USB mouse
- No additional software needed on Windows PC
- Most secure and reliable method

#### Option B: USB-to-Serial Adapter
```bash
# Connect USB-to-Serial adapter to Pi
# Install pyserial on Pi
pip3 install pyserial

# On Windows PC, run the mouse receiver
python windows_mouse_receiver.py
```

**What this does:**
- Uses serial communication between Pi and Windows PC
- Requires Windows software to receive commands
- More compatible with older systems
- Good fallback option

### Step 6: Configure Permissions

```bash
# Add user to input group for mouse control
sudo usermod -a -G input $USER

# Add user to video group for video capture
sudo usermod -a -G video $USER

# You may need to log out and back in for group changes to take effect
# Or restart the Pi
sudo reboot
```

### Step 7: Test Your Setup

```bash
# Test video capture
python3 -c "
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    print('✅ Video capture working!')
    ret, frame = cap.read()
    if ret:
        print('✅ Video frames are being captured')
    else:
        print('⚠️  Video device open but no frames received')
    cap.release()
else:
    print('❌ Video capture failed - check device permissions')
"

# Test mouse control (if using pyautogui fallback)
python3 -c "
import pyautogui
try:
    size = pyautogui.size()
    print(f'✅ Mouse control available - Screen size: {size[0]}x{size[1]}')
except Exception as e:
    print(f'❌ Mouse control failed: {e}')
"

# Test all components
python3 test_setup.py
```

**Expected Output:**
- ✅ Video capture working!
- ✅ Video frames are being captured
- ✅ Mouse control available - Screen size: 1920x1080
- ✅ All tests passed! Your setup is ready.

## 🚀 Usage

### Step 1: Start the Server

```bash
# Method 1: Direct execution
python3 pi_server.py

# Method 2: Using startup script
./start_server.sh

# Method 3: Using systemd service (if installed)
sudo systemctl start pi-remote-control
```

**Server will start on port 8080. Access at:**
- `http://<PI_IP>:8080/` - Main web interface (locked by default)
- `http://<PI_IP>:8080/video_feed` - Direct video stream (requires unlock)
- `http://<PI_IP>:8080/status` - Server status API

**🔐 Security Note**: The system starts LOCKED for security. You must unlock it before accessing the controls.

### Step 2: Find Your Pi's IP Address

```bash
# Method 1: Using hostname
hostname -I

# Method 2: Using ifconfig
ifconfig | grep inet

# Method 3: Using ip command
ip addr show | grep inet
```

**Example output:** `192.168.1.100` - Use this as `<PI_IP>`

### Step 3: Unlock the System

You have two ways to unlock the system:

#### Method 1: Web Interface (Recommended)
1. **Open a web browser** on any device on the same network (phone, tablet, laptop)
2. **Navigate to** `http://<PI_IP>:8080/` (e.g., `http://192.168.1.100:8080/`)
3. **You'll see a lock screen** with a black video and password field
4. **Enter password "yes1"** and click "Unlock System"
5. **System unlocks** and shows live video stream

#### Method 2: Keyboard Input (Alternative)
1. **Type "yes1"** anywhere on the connected Windows computer
2. **The system will automatically unlock** (if keyboard monitoring is enabled)
3. **You can then access** the web interface

### Step 4: Use Remote Control

1. **Once unlocked**, you'll see the live video stream from your Windows PC
2. **Click anywhere on the video** to control the Windows PC mouse
3. **Mouse moves smoothly** from current position to clicked location
4. **System auto-locks** after 5 minutes of inactivity for security

### Step 5: Configure Settings (Optional)

1. **Click "🖱️ Mouse Settings"** to adjust movement behavior
2. **Adjust sliders** for:
   - **Movement Duration**: How fast the mouse moves (0.1s - 2.0s)
   - **Movement Steps**: How smooth the movement is (5 - 100 steps)
   - **Min Distance**: Minimum distance to trigger smooth movement
3. **Click "💾 Save Settings"** to apply changes
4. **Click "🧪 Test Movement"** to see the effect

## 🖥️ Windows PC Setup

The Windows PC requires **no software installation**. Just ensure:

### Hardware Connections
- **HDMI output** is connected to the capture card
- **USB mouse/keyboard** is connected to the Pi (for input emulation)
- **Pi is connected** to the Windows PC via USB (for mouse control)

### Windows PC Requirements
- **No special software needed** - Pi handles everything
- **HDMI output enabled** - Make sure Windows is outputting to the capture card
- **User session active** - Pi needs to control the same user session
- **Screen not locked** - Pi can't control locked screens

### Optional: Windows Mouse Receiver (Serial Mode Only)
If using USB-to-Serial adapter, you need to run the Windows receiver:

```bash
# On Windows PC
python windows_mouse_receiver.py
```

This receives serial commands from the Pi and controls the mouse.

## ⚙️ Configuration

### Video Settings

Edit `pi_server.py` to modify video capture settings:

```python
# In VideoCapture.__init__()
self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)   # Width
self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)  # Height
self.cap.set(cv2.CAP_PROP_FPS, 30)             # FPS
```

**Available resolutions:**
- 1920x1080 (1080p) - Recommended
- 1280x720 (720p) - Lower bandwidth
- 2560x1440 (1440p) - Higher quality (requires more bandwidth)

### Network Settings

To change the port or host:

```python
# In main() function
app.run(host='0.0.0.0', port=8080, debug=False, threaded=True)
```

**Common port options:**
- `8080` - Default port
- `36942` - Alternative port (used in simple version)
- `80` - Standard HTTP port (requires sudo)

### Security Settings

```python
# Authentication settings
UNLOCK_PASSWORD = "yes1"           # Change this password
UNLOCK_TIMEOUT = 300               # Auto-lock after 5 minutes
```

### Mouse Movement Settings

```python
# Mouse movement settings
MOUSE_MOVE_DURATION = 0.3          # Movement duration (seconds)
MOUSE_MOVE_STEPS = 20              # Number of movement steps
MOUSE_MIN_DISTANCE = 5             # Minimum distance for smooth movement
```

**Or configure via web interface:**
1. Click "🖱️ Mouse Settings"
2. Adjust sliders
3. Click "💾 Save Settings"

## 🔧 Troubleshooting

### Video Not Showing

**Problem:** Black screen or no video stream

**Solutions:**
1. **Check if capture device is detected:**
   ```bash
   ls /dev/video*
   # Should show /dev/video0 or similar
   ```

2. **Test with a different application:**
   ```bash
   vlc v4l2:///dev/video0
   # Press 'q' to quit
   ```

3. **Check permissions:**
   ```bash
   ls -la /dev/video0
   # Should show read/write permissions
   ```

4. **Check USB connections:**
   - Try different USB ports (USB 3.0 preferred)
   - Check if capture card is properly connected
   - Some cards need specific drivers

5. **Check Windows PC:**
   - Ensure HDMI output is enabled
   - Try different HDMI ports on Windows PC
   - Check if Windows is outputting to the capture card

### Mouse Clicks Not Working

**Problem:** Clicks don't register on Windows PC

**Solutions:**
1. **Check if pyautogui can access the display:**
   ```bash
   python3 -c "import pyautogui; print(pyautogui.size())"
   # Should show screen resolution
   ```

2. **Ensure the Pi is in the same user session as the Windows PC**

3. **Check if the Windows PC is not locked or in a secure desktop**

4. **For USB Gadget mode:**
   ```bash
   # Check if USB gadget is enabled
   ls /sys/kernel/config/usb_gadget/
   ```

5. **For Serial mode:**
   - Ensure Windows receiver is running
   - Check serial port connections
   - Verify COM port settings

### Performance Issues

**Problem:** Slow or choppy video

**Solutions:**
1. **Reduce video quality:**
   ```python
   ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 60])
   ```

2. **Lower the frame rate:**
   ```python
   self.cap.set(cv2.CAP_PROP_FPS, 15)
   ```

3. **Reduce resolution:**
   ```python
   self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
   self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
   ```

4. **Check network bandwidth:**
   - Use Ethernet instead of WiFi
   - Check for network congestion
   - Try different network settings

### Connection Issues

**Problem:** Can't access web interface

**Solutions:**
1. **Check Pi's IP address:**
   ```bash
   hostname -I
   ```

2. **Check if server is running:**
   ```bash
   ps aux | grep python
   ```

3. **Check firewall settings:**
   ```bash
   sudo ufw status
   ```

4. **Try different port:**
   - Change port in `pi_server.py`
   - Try port 80 (requires sudo)

### Authentication Issues

**Problem:** Can't unlock system

**Solutions:**
1. **Check password:** Default is "yes1"
2. **Clear browser cache:** Try incognito/private mode
3. **Check session:** Restart server if needed
4. **Try keyboard input:** Type "yes1" on Windows PC

## 📡 API Endpoints

### Web Interface
- `GET /` - Main web interface (locked by default)
- `GET /video_feed` - MJPEG video stream (requires unlock)

### Mouse Control
- `POST /click` - Send mouse click
  ```json
  {
    "x": 100,
    "y": 200,
    "width": 1920,
    "height": 1080
  }
  ```

### Authentication
- `POST /unlock` - Unlock system with password
  ```json
  {
    "password": "yes1"
  }
  ```
- `POST /lock` - Manually lock system
- `GET /status` - Server status and settings

### Configuration
- `POST /config/mouse` - Configure mouse movement settings
  ```json
  {
    "duration": 0.3,
    "steps": 20,
    "min_distance": 5
  }
  ```

## 🔒 Security Notes

### Current Security Features
- **Password Protection**: System locked by default
- **Session Management**: Auto-lock after timeout
- **Stealth Mode**: Shows black screen to unauthorized users
- **Local Network Only**: Runs on local network by default

### Security Considerations
- **Change Default Password**: Modify `UNLOCK_PASSWORD` in code
- **Use Firewall**: Restrict access to specific IP addresses
- **VPN Access**: Use VPN for remote access
- **Regular Updates**: Keep system and dependencies updated
- **Monitor Access**: Check logs for unauthorized access attempts

### Important Warnings
- **Full Control**: The Pi has complete control over the Windows PC
- **Network Access**: Server runs on all interfaces (0.0.0.0) by default
- **No Encryption**: Video stream is not encrypted (local network only)
- **Physical Access**: Anyone with physical access to the Pi can control the PC

## 📁 File Structure

```
rabarypicheat/
├── pi_server.py              # Main server (full version)
├── simple_pi_server.py       # Simple server (black screen default)
├── requirements.txt          # Python dependencies
├── simple_requirements.txt   # Simple version dependencies
├── templates/
│   ├── index.html           # Main web interface
│   └── locked.html          # Lock screen interface
├── usb_mouse_controller.py  # USB HID mouse control
├── serial_mouse_controller.py # Serial mouse control
├── windows_mouse_receiver.py # Windows PC receiver
├── keyboard_monitor.py      # Keyboard monitoring
├── test_setup.py           # Setup verification
├── setup_usb_gadget.sh     # USB gadget setup
├── start_server.sh         # Linux startup script
├── start_server.bat        # Windows startup script
├── pi-remote-control.service # Systemd service
└── README.md               # This file
```

## 🚀 Quick Start Guide

### For Beginners
1. **Flash Raspberry Pi OS** to microSD card
2. **Connect hardware** (HDMI capture card, USB connections)
3. **Install dependencies**: `pip3 install -r requirements.txt`
4. **Run setup**: `python3 test_setup.py`
5. **Start server**: `python3 pi_server.py`
6. **Access**: `http://<PI_IP>:8080/`
7. **Unlock**: Enter password "yes1"

### For Advanced Users
1. **Use virtual environment**: `python3 -m venv pi_remote_env`
2. **Configure USB gadget**: `sudo ./setup_usb_gadget.sh`
3. **Install as service**: `sudo ./install_service.sh`
4. **Customize settings** in `pi_server.py`
5. **Set up firewall** for security

## 📝 License

This project is provided as-is for educational and personal use. Use responsibly and in accordance with local laws and regulations.

## 🆘 Support

### Getting Help
1. **Check troubleshooting section** above
2. **Verify hardware connections** and setup
3. **Check system logs**: `journalctl -u pi-remote-control`
4. **Test individual components** separately
5. **Check GitHub issues** (if available)

### Common Issues
- **Video not showing**: Check HDMI capture card connections
- **Mouse not working**: Verify USB connections and permissions
- **Can't access web interface**: Check IP address and firewall
- **Performance issues**: Reduce video quality or resolution

### Contributing
- Report bugs and issues
- Suggest new features
- Improve documentation
- Submit pull requests

---

**⚠️ Disclaimer**: This tool provides remote control capabilities. Use responsibly and only on systems you own or have explicit permission to control. The authors are not responsible for any misuse of this software.
