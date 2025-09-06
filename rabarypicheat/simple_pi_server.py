#!/usr/bin/env python3
"""
Simple Raspberry Pi Remote Control Server
Shows black screen by default, requires password to unlock
"""

import cv2
import pyautogui
import json
import threading
import time
from flask import Flask, request, session, render_template_string, Response, jsonify
import numpy as np
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = "supersecret"  # required for session cookies

# Authentication settings
PASSWORD = "yes1"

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
            
    def _smooth_move(self, start_x, start_y, end_x, end_y, duration=0.3):
        """Smoothly move mouse from start to end position"""
        try:
            # Calculate distance
            distance = ((end_x - start_x) ** 2 + (end_y - start_y) ** 2) ** 0.5
            
            # If distance is very small, just move directly
            if distance < 5:
                pyautogui.moveTo(end_x, end_y)
                return
                
            # Calculate number of steps based on distance
            steps = max(10, int(distance / 10))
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
            # Send a black frame if no video available
            black_frame = np.zeros((480, 640, 3), dtype=np.uint8)
            ret, buffer = cv2.imencode('.jpg', black_frame)
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.033)  # ~30 FPS

def generate_black_frames():
    """Generator function for black screen streaming"""
    while True:
        # Always send black frame
        black_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        ret, buffer = cv2.imencode('.jpg', black_frame)
        if ret:
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        time.sleep(0.033)  # ~30 FPS

@app.route("/", methods=["GET", "POST"])
def index():
    """Main page - shows unlock form or video stream"""
    if request.method == "POST":
        code = request.form.get("code")
        if code == PASSWORD:
            session["unlocked"] = True
            logger.info("System unlocked via password")
    
    if not session.get("unlocked"):
        # Show unlock form
        return render_template_string('''
<!DOCTYPE html>
<html>
<head>
    <title>System Locked</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #000;
            color: #fff;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
        }
        .container {
            text-align: center;
            background: #111;
            padding: 40px;
            border-radius: 10px;
            border: 1px solid #333;
        }
        h2 {
            color: #fff;
            margin-bottom: 30px;
        }
        input[type="password"] {
            padding: 15px;
            font-size: 18px;
            border: 1px solid #555;
            background: #222;
            color: #fff;
            border-radius: 5px;
            width: 200px;
            margin-right: 10px;
        }
        button {
            padding: 15px 30px;
            font-size: 18px;
            background: #007bff;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
        }
        button:hover {
            background: #0056b3;
        }
        .video-container {
            background: #000;
            border: 1px solid #333;
            border-radius: 5px;
            margin-top: 20px;
            overflow: hidden;
        }
        #videoStream {
            width: 100%;
            height: auto;
            display: block;
        }
    </style>
</head>
<body>
    <div class="container">
        <h2>🔒 System Locked</h2>
        <p>Enter unlock code to access remote control</p>
        <form method="POST">
            <input name="code" type="password" placeholder="Enter code..." autofocus />
            <button type="submit">Unlock</button>
        </form>
        
        <div class="video-container">
            <img src="{{ url_for('video_feed') }}" id="videoStream" alt="Video Stream" />
        </div>
        <p style="margin-top: 20px; color: #666; font-size: 14px;">
            System appears offline until unlocked
        </p>
    </div>
</body>
</html>
        ''')
    else:
        # Show video + click handler
        return render_template_string('''
<!DOCTYPE html>
<html>
<head>
    <title>Remote PC Control</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #000;
            color: #fff;
            margin: 0;
            padding: 20px;
        }
        .header {
            text-align: center;
            margin-bottom: 20px;
        }
        .video-container {
            background: #000;
            border: 2px solid #333;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 0 20px rgba(0, 123, 255, 0.3);
        }
        #video {
            width: 100%;
            height: auto;
            display: block;
            cursor: crosshair;
        }
        .controls {
            text-align: center;
            margin-top: 20px;
        }
        .btn {
            background: #dc3545;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            margin: 0 10px;
        }
        .btn:hover {
            background: #c82333;
        }
        .status {
            text-align: center;
            margin-top: 10px;
            color: #28a745;
        }
    </style>
</head>
<body>
    <div class="header">
        <h2>🖥️ Remote PC Control</h2>
        <p>Click anywhere on the video to control the Windows PC</p>
    </div>
    
    <div class="video-container">
        <img src="{{ url_for('video_feed') }}" width="1280" height="720" id="video" alt="Video Stream">
    </div>
    
    <div class="controls">
        <button class="btn" onclick="lockSystem()">🔒 Lock System</button>
    </div>
    
    <div class="status" id="status">System Unlocked - Click to control</div>
    
    <script>
        const img = document.getElementById("video");
        let clickCount = 0;
        
        img.addEventListener("click", function(e) {
            const rect = e.target.getBoundingClientRect();
            const x = e.offsetX;
            const y = e.offsetY;
            
            // Show click animation
            const indicator = document.createElement('div');
            indicator.style.position = 'absolute';
            indicator.style.left = (e.clientX - 10) + 'px';
            indicator.style.top = (e.clientY - 10) + 'px';
            indicator.style.width = '20px';
            indicator.style.height = '20px';
            indicator.style.border = '3px solid #ff6b6b';
            indicator.style.borderRadius = '50%';
            indicator.style.pointerEvents = 'none';
            indicator.style.animation = 'clickAnimation 0.6s ease-out';
            document.body.appendChild(indicator);
            
            setTimeout(() => {
                indicator.remove();
            }, 600);
            
            // Send click to server
            fetch('/click', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({x: x, y: y, width: rect.width, height: rect.height})
            })
            .then(response => response.json())
            .then(data => {
                clickCount++;
                document.getElementById('status').textContent = 
                    `Click #${clickCount} sent to PC at (${Math.round(x)}, ${Math.round(y)})`;
            })
            .catch(error => {
                console.error('Click error:', error);
                document.getElementById('status').textContent = 'Click failed - check connection';
            });
        });
        
        function lockSystem() {
            if (confirm('Lock the system? You will need to enter the password again.')) {
                fetch('/lock', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'}
                })
                .then(() => {
                    window.location.reload();
                });
            }
        }
        
        // Add click animation CSS
        const style = document.createElement('style');
        style.textContent = `
            @keyframes clickAnimation {
                0% { transform: scale(0); opacity: 1; }
                100% { transform: scale(3); opacity: 0; }
            }
        `;
        document.head.appendChild(style);
    </script>
</body>
</html>
        ''')

@app.route('/video_feed')
def video_feed():
    """Video streaming route - shows black screen if locked"""
    if not session.get("unlocked"):
        return Response(generate_black_frames(),
                       mimetype='multipart/x-mixed-replace; boundary=frame')
    else:
        return Response(generate_frames(),
                       mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/click', methods=['POST'])
def handle_click():
    """Handle mouse click from remote client"""
    if not session.get("unlocked"):
        return jsonify({'status': 'error', 'message': 'System locked'}), 403
        
    try:
        data = request.get_json()
        
        if not data or 'x' not in data or 'y' not in data:
            return jsonify({'error': 'Missing coordinates'}), 400
            
        browser_x = data['x']
        browser_y = data['y']
        browser_width = data.get('width', 1280)
        browser_height = data.get('height', 720)
        
        success = mouse_controller.click(browser_x, browser_y, browser_width, browser_height)
        
        if success:
            return jsonify({'status': 'success'})
        else:
            return jsonify({'status': 'error', 'message': 'Click failed'}), 500
            
    except Exception as e:
        logger.error(f"Error handling click: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/lock', methods=['POST'])
def lock():
    """Lock the system"""
    session.pop('unlocked', None)
    return jsonify({'success': True})

def main():
    """Main function to start the server"""
    logger.info("Starting Simple Raspberry Pi Server...")
    
    # Start video capture
    if not video_capture.start():
        logger.error("Failed to start video capture. Exiting.")
        return
        
    try:
        # Start Flask server on port 36942
        logger.info("Starting web server on http://localhost:36942/")
        logger.info("System is LOCKED by default - enter 'yes1' to unlock")
        app.run(host='0.0.0.0', port=36942, debug=False, threaded=True)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        video_capture.stop()

if __name__ == '__main__':
    main()
