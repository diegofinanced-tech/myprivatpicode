#!/usr/bin/env python3
"""
Raspberry Pi Server for HDMI Capture and Remote Control
Acts as middleman between Windows PC (via HDMI/USB) and remote clients
"""

import cv2
import pyautogui
import json
import threading
import time
from flask import Flask, render_template, Response, request, jsonify, session, redirect, url_for
import numpy as np
import logging
# USB imports removed - using separate usb_mouse_controller.py
import struct
import hashlib
import secrets

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # Generate a random secret key for sessions

# Authentication settings
UNLOCK_PASSWORD = "yes1"
UNLOCK_TIMEOUT = 300  # 5 minutes in seconds

# Mouse movement settings
MOUSE_MOVE_DURATION = 0.3  # Duration for smooth mouse movement (seconds)
MOUSE_MOVE_STEPS = 20      # Number of steps for smooth movement
MOUSE_MIN_DISTANCE = 5     # Minimum distance to trigger smooth movement

class AuthenticationSystem:
    def __init__(self):
        self.is_unlocked = False
        self.unlock_time = 0
        self.typed_text = ""
        self.password = UNLOCK_PASSWORD
        self.monitoring = False
        
    def start_monitoring(self):
        """Start monitoring keyboard input for password"""
        if not self.monitoring:
            self.monitoring = True
            self.monitor_thread = threading.Thread(target=self._monitor_keyboard)
            self.monitor_thread.daemon = True
            self.monitor_thread.start()
            logger.info("Started keyboard monitoring for password")
            
    def _monitor_keyboard(self):
        """Monitor keyboard input for password (simplified version)"""
        try:
            import pynput
            from pynput import keyboard
            
            def on_press(key):
                try:
                    if hasattr(key, 'char') and key.char:
                        self.typed_text += key.char
                        # Keep only last 10 characters
                        self.typed_text = self.typed_text[-10:]
                        
                        # Check if password is typed
                        if self.password in self.typed_text:
                            self.unlock()
                            self.typed_text = ""  # Reset after unlock
                            
                except AttributeError:
                    pass
                    
            def on_release(key):
                if key == keyboard.Key.esc:
                    return False
                    
            # Start listening
            with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
                listener.join()
                
        except ImportError:
            logger.warning("pynput not available, using fallback monitoring")
            self._fallback_monitoring()
            
    def _fallback_monitoring(self):
        """Fallback monitoring using pyautogui"""
        while self.monitoring:
            try:
                # This is a simplified fallback - in practice, you'd need more sophisticated monitoring
                time.sleep(0.1)
            except Exception as e:
                logger.error(f"Fallback monitoring error: {e}")
                break
                
    def unlock(self):
        """Unlock the system"""
        self.is_unlocked = True
        self.unlock_time = time.time()
        logger.info("System unlocked via password")
        
    def check_unlock_status(self):
        """Check if system is still unlocked"""
        if self.is_unlocked:
            # Check if timeout has passed
            if time.time() - self.unlock_time > UNLOCK_TIMEOUT:
                self.is_unlocked = False
                logger.info("System locked due to timeout")
        return self.is_unlocked
        
    def lock(self):
        """Manually lock the system"""
        self.is_unlocked = False
        logger.info("System manually locked")

# Initialize authentication system
auth_system = AuthenticationSystem()

class VideoCapture:
    def __init__(self, device_id=0):
        """Initialize video capture from HDMI capture card"""
        self.device_id = device_id
        self.cap = None
        self.frame = None
        self.lock = threading.Lock()
        self.running = False
        
    def start(self):
        """Start video capture in a separate thread"""
        self.running = True
        self.cap = cv2.VideoCapture(self.device_id)
        
        if not self.cap.isOpened():
            logger.error(f"Failed to open video device {self.device_id}")
            return False
            
        # Set resolution and FPS for better performance
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        # Start capture thread
        self.capture_thread = threading.Thread(target=self._capture_loop)
        self.capture_thread.daemon = True
        self.capture_thread.start()
        
        logger.info(f"Video capture started on device {self.device_id}")
        return True
        
    def _capture_loop(self):
        """Main capture loop running in separate thread"""
        while self.running:
            ret, frame = self.cap.read()
            if ret:
                with self.lock:
                    self.frame = frame.copy()
            else:
                logger.warning("Failed to read frame from capture device")
                time.sleep(0.1)
                
    def get_frame(self):
        """Get the latest captured frame"""
        with self.lock:
            return self.frame.copy() if self.frame is not None else None
            
    def stop(self):
        """Stop video capture"""
        self.running = False
        if self.cap:
            self.cap.release()

# USBHIDMouse class removed - using separate usb_mouse_controller.py

class MouseController:
    def __init__(self):
        """Initialize mouse controller for Windows PC"""
        # Disable pyautogui failsafe for remote operation
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0.01  # Minimal pause for responsiveness
        
        # Get Windows PC resolution
        self.pc_width, self.pc_height = pyautogui.size()
        logger.info(f"Windows PC resolution: {self.pc_width}x{self.pc_height}")
        
    def map_coordinates(self, browser_x, browser_y, browser_width, browser_height):
        """Map browser coordinates to Windows PC coordinates"""
        # Calculate scaling factors
        scale_x = self.pc_width / browser_width
        scale_y = self.pc_height / browser_height
        
        # Map coordinates
        pc_x = int(browser_x * scale_x)
        pc_y = int(browser_y * scale_y)
        
        # Ensure coordinates are within bounds
        pc_x = max(0, min(pc_x, self.pc_width - 1))
        pc_y = max(0, min(pc_y, self.pc_height - 1))
        
        return pc_x, pc_y
        
    def click(self, browser_x, browser_y, browser_width, browser_height):
        """Perform mouse click on Windows PC with smooth movement"""
        try:
            pc_x, pc_y = self.map_coordinates(browser_x, browser_y, browser_width, browser_height)
            
            # Get current mouse position
            current_x, current_y = pyautogui.position()
            
            # Smoothly move mouse to target position
            self._smooth_move(current_x, current_y, pc_x, pc_y)
            
            # Perform click
            pyautogui.click()
            logger.info(f"Clicked at PC coordinates: ({pc_x}, {pc_y})")
            return True
        except Exception as e:
            logger.error(f"Failed to perform mouse click: {e}")
            return False
            
    def _smooth_move(self, start_x, start_y, end_x, end_y, duration=None):
        """Smoothly move mouse from start to end position"""
        if duration is None:
            duration = MOUSE_MOVE_DURATION
            
        try:
            # Calculate distance
            distance = ((end_x - start_x) ** 2 + (end_y - start_y) ** 2) ** 0.5
            
            # If distance is very small, just move directly
            if distance < MOUSE_MIN_DISTANCE:
                pyautogui.moveTo(end_x, end_y)
                return
                
            # Calculate number of steps based on distance
            steps = max(MOUSE_MOVE_STEPS, int(distance / 10))
            step_duration = duration / steps
            
            # Calculate step increments
            step_x = (end_x - start_x) / steps
            step_y = (end_y - start_y) / steps
            
            # Move in steps
            for i in range(steps + 1):
                current_x = int(start_x + (step_x * i))
                current_y = int(start_y + (step_y * i))
                pyautogui.moveTo(current_x, current_y)
                time.sleep(step_duration)
                
        except Exception as e:
            logger.error(f"Failed to smooth move mouse: {e}")
            # Fallback to direct move
            pyautogui.moveTo(end_x, end_y)

# Initialize components
video_capture = VideoCapture()

# Try USB HID mouse first, fallback to regular mouse controller
try:
    from usb_mouse_controller import USBHIDMouse
    mouse_controller = USBHIDMouse()
    logger.info("Using USB HID mouse controller")
except Exception as e:
    logger.warning(f"USB HID mouse not available, using fallback: {e}")
    mouse_controller = MouseController()

def generate_frames():
    """Generator function for video streaming"""
    while True:
        frame = video_capture.get_frame()
        if frame is not None:
            # Encode frame as JPEG
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        else:
            # Send a placeholder frame if no video available
            placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(placeholder, "No Video Signal", (200, 240), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            ret, buffer = cv2.imencode('.jpg', placeholder)
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.033)  # ~30 FPS

@app.route('/')
def index():
    """Serve the main web interface"""
    if not auth_system.check_unlock_status():
        return render_template('locked.html')
    return render_template('index.html')

@app.route('/unlock', methods=['POST'])
def unlock():
    """Unlock the system with password"""
    data = request.get_json()
    password = data.get('password', '')
    
    if password == UNLOCK_PASSWORD:
        auth_system.unlock()
        return jsonify({'success': True, 'message': 'System unlocked'})
    else:
        return jsonify({'success': False, 'message': 'Invalid password'}), 401

@app.route('/lock', methods=['POST'])
def lock():
    """Manually lock the system"""
    auth_system.lock()
    return jsonify({'success': True, 'message': 'System locked'})

@app.route('/status')
def status():
    """Get server status"""
    return jsonify({
        'video_capture': video_capture.running,
        'pc_resolution': f"{mouse_controller.pc_width}x{mouse_controller.pc_height}",
        'unlocked': auth_system.check_unlock_status(),
        'mouse_settings': {
            'duration': MOUSE_MOVE_DURATION,
            'steps': MOUSE_MOVE_STEPS,
            'min_distance': MOUSE_MIN_DISTANCE
        },
        'status': 'running'
    })

@app.route('/config/mouse', methods=['POST'])
def configure_mouse():
    """Configure mouse movement settings"""
    if not auth_system.check_unlock_status():
        return jsonify({'error': 'Access denied'}), 403
        
    try:
        data = request.get_json()
        
        global MOUSE_MOVE_DURATION, MOUSE_MOVE_STEPS, MOUSE_MIN_DISTANCE
        
        if 'duration' in data:
            MOUSE_MOVE_DURATION = max(0.1, min(2.0, float(data['duration'])))
        if 'steps' in data:
            MOUSE_MOVE_STEPS = max(5, min(100, int(data['steps'])))
        if 'min_distance' in data:
            MOUSE_MIN_DISTANCE = max(1, min(50, int(data['min_distance'])))
            
        return jsonify({
            'success': True,
            'settings': {
                'duration': MOUSE_MOVE_DURATION,
                'steps': MOUSE_MOVE_STEPS,
                'min_distance': MOUSE_MIN_DISTANCE
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    if not auth_system.check_unlock_status():
        return Response("Access denied", status=403)
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/click', methods=['POST'])
def handle_click():
    """Handle mouse click from remote client"""
    if not auth_system.check_unlock_status():
        return jsonify({'status': 'error', 'message': 'Access denied'}), 403
        
    try:
        data = request.get_json()
        
        if not data or 'x' not in data or 'y' not in data:
            return jsonify({'error': 'Missing coordinates'}), 400
            
        browser_x = data['x']
        browser_y = data['y']
        browser_width = data.get('width', 1920)
        browser_height = data.get('height', 1080)
        
        success = mouse_controller.click(browser_x, browser_y, browser_width, browser_height)
        
        if success:
            return jsonify({'status': 'success'})
        else:
            return jsonify({'status': 'error', 'message': 'Click failed'}), 500
            
    except Exception as e:
        logger.error(f"Error handling click: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/status')
def status():
    """Get server status"""
    return jsonify({
        'video_capture': video_capture.running,
        'pc_resolution': f"{mouse_controller.pc_width}x{mouse_controller.pc_height}",
        'status': 'running'
    })

def main():
    """Main function to start the server"""
    logger.info("Starting Raspberry Pi Server...")
    
    # Start authentication system
    auth_system.start_monitoring()
    logger.info("Authentication system started - type 'yes1' on the computer to unlock")
    
    # Start video capture
    if not video_capture.start():
        logger.error("Failed to start video capture. Exiting.")
        return
        
    try:
        # Start Flask server
        logger.info("Starting web server on port 8080...")
        logger.info("System is LOCKED - type 'yes1' on the computer to unlock")
        app.run(host='0.0.0.0', port=8080, debug=False, threaded=True)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        video_capture.stop()

if __name__ == '__main__':
    main()
