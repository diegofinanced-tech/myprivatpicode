#!/usr/bin/env python3
"""
Windows Mouse Receiver
Receives serial commands from Raspberry Pi and controls Windows mouse
Run this on the Windows PC that's connected to the Pi
"""

import serial
import pyautogui
import time
import logging
import threading

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WindowsMouseReceiver:
    def __init__(self, port='COM3', baudrate=9600):
        """Initialize Windows mouse receiver"""
        self.port = port
        self.baudrate = baudrate
        self.serial_conn = None
        self.running = False
        
        # Configure pyautogui
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0.01
        
        # Get screen resolution
        self.screen_width, self.screen_height = pyautogui.size()
        logger.info(f"Screen resolution: {self.screen_width}x{self.screen_height}")
        
    def connect(self):
        """Connect to serial port"""
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=1
            )
            logger.info(f"Connected to {self.port} at {self.baudrate} baud")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to serial port: {e}")
            return False
            
    def process_command(self, command, x, y):
        """Process mouse command"""
        try:
            if command == "CLICK":
                self._smooth_click(x, y)
                logger.info(f"Clicked at ({x}, {y})")
            elif command == "MOVE":
                self._smooth_move(x, y)
                logger.info(f"Moved to ({x}, {y})")
            elif command == "RIGHT_CLICK":
                self._smooth_right_click(x, y)
                logger.info(f"Right clicked at ({x}, {y})")
            elif command == "DOUBLE_CLICK":
                self._smooth_double_click(x, y)
                logger.info(f"Double clicked at ({x}, {y})")
            else:
                logger.warning(f"Unknown command: {command}")
        except Exception as e:
            logger.error(f"Failed to process command {command}: {e}")
            
    def _smooth_move(self, target_x, target_y, duration=0.3):
        """Smoothly move mouse to target position"""
        try:
            # Get current position
            current_x, current_y = pyautogui.position()
            
            # Calculate distance
            distance = ((target_x - current_x) ** 2 + (target_y - current_y) ** 2) ** 0.5
            
            # If distance is very small, just move directly
            if distance < 5:
                pyautogui.moveTo(target_x, target_y)
                return
                
            # Calculate number of steps based on distance
            steps = max(10, int(distance / 10))
            step_duration = duration / steps
            
            # Calculate step increments
            step_x = (target_x - current_x) / steps
            step_y = (target_y - current_y) / steps
            
            # Move in steps
            for i in range(steps + 1):
                current_x = int(current_x + (step_x * i))
                current_y = int(current_y + (step_y * i))
                pyautogui.moveTo(current_x, current_y)
                time.sleep(step_duration)
                
        except Exception as e:
            logger.error(f"Failed to smooth move mouse: {e}")
            # Fallback to direct move
            pyautogui.moveTo(target_x, target_y)
            
    def _smooth_click(self, x, y, duration=0.3):
        """Smoothly move and click"""
        self._smooth_move(x, y, duration)
        pyautogui.click()
        
    def _smooth_right_click(self, x, y, duration=0.3):
        """Smoothly move and right click"""
        self._smooth_move(x, y, duration)
        pyautogui.rightClick()
        
    def _smooth_double_click(self, x, y, duration=0.3):
        """Smoothly move and double click"""
        self._smooth_move(x, y, duration)
        pyautogui.doubleClick()
            
    def listen(self):
        """Listen for serial commands"""
        if not self.serial_conn:
            logger.error("Serial connection not available")
            return
            
        self.running = True
        logger.info("Listening for mouse commands...")
        
        while self.running:
            try:
                # Read line from serial
                line = self.serial_conn.readline().decode().strip()
                
                if line:
                    logger.debug(f"Received: {line}")
                    
                    # Parse command: COMMAND,X,Y
                    parts = line.split(',')
                    if len(parts) >= 3:
                        command = parts[0]
                        x = int(parts[1])
                        y = int(parts[2])
                        
                        # Process command in separate thread to avoid blocking
                        threading.Thread(
                            target=self.process_command,
                            args=(command, x, y)
                        ).start()
                    else:
                        logger.warning(f"Invalid command format: {line}")
                        
            except Exception as e:
                logger.error(f"Error reading serial data: {e}")
                time.sleep(0.1)
                
    def stop(self):
        """Stop listening"""
        self.running = False
        if self.serial_conn:
            self.serial_conn.close()
            logger.info("Serial connection closed")
            
    def run(self):
        """Main run loop"""
        if not self.connect():
            return
            
        try:
            self.listen()
        except KeyboardInterrupt:
            logger.info("Stopping...")
        finally:
            self.stop()

def main():
    """Main function"""
    print("Windows Mouse Receiver")
    print("=====================")
    print("This program receives mouse commands from Raspberry Pi")
    print("and controls the Windows mouse.")
    print()
    
    # Try to find available COM ports
    import serial.tools.list_ports
    ports = serial.tools.list_ports.comports()
    
    if not ports:
        print("No COM ports found. Make sure the Pi is connected via USB.")
        return
        
    print("Available COM ports:")
    for i, port in enumerate(ports):
        print(f"{i+1}. {port.device} - {port.description}")
    
    # Let user select port
    try:
        choice = input(f"\nSelect port (1-{len(ports)}): ")
        port_index = int(choice) - 1
        selected_port = ports[port_index].device
    except (ValueError, IndexError):
        print("Invalid selection, using first available port")
        selected_port = ports[0].device
        
    print(f"Using port: {selected_port}")
    print("Press Ctrl+C to stop")
    print()
    
    # Start receiver
    receiver = WindowsMouseReceiver(port=selected_port)
    receiver.run()

if __name__ == '__main__':
    main()
