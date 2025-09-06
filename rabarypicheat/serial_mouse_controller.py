#!/usr/bin/env python3
"""
Serial Mouse Controller for Raspberry Pi
Uses USB-to-Serial adapter to send mouse commands to Windows PC
"""

import serial
import time
import logging
import struct

logger = logging.getLogger(__name__)

class SerialMouseController:
    def __init__(self, port='/dev/ttyUSB0', baudrate=9600):
        """Initialize serial mouse controller"""
        self.port = port
        self.baudrate = baudrate
        self.serial_conn = None
        self.pc_width = 1920
        self.pc_height = 1080
        
        # Try to open serial connection
        self._open_serial()
        
    def _open_serial(self):
        """Open serial connection"""
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=1
            )
            logger.info(f"Serial connection opened: {self.port}")
            return True
        except Exception as e:
            logger.error(f"Failed to open serial connection: {e}")
            self.serial_conn = None
            return False
            
    def map_coordinates(self, browser_x, browser_y, browser_width, browser_height):
        """Map browser coordinates to Windows PC coordinates"""
        scale_x = self.pc_width / browser_width
        scale_y = self.pc_height / browser_height
        
        pc_x = int(browser_x * scale_x)
        pc_y = int(browser_y * scale_y)
        
        pc_x = max(0, min(pc_x, self.pc_width - 1))
        pc_y = max(0, min(pc_y, self.pc_height - 1))
        
        return pc_x, pc_y
        
    def send_mouse_command(self, command, x=0, y=0):
        """Send mouse command via serial"""
        if self.serial_conn is None:
            logger.error("Serial connection not available")
            return False
            
        try:
            # Simple protocol: COMMAND,X,Y\n
            message = f"{command},{x},{y}\n"
            self.serial_conn.write(message.encode())
            logger.debug(f"Sent: {message.strip()}")
            return True
        except Exception as e:
            logger.error(f"Failed to send serial command: {e}")
            return False
            
    def click(self, browser_x, browser_y, browser_width, browser_height):
        """Perform mouse click with smooth movement"""
        try:
            pc_x, pc_y = self.map_coordinates(browser_x, browser_y, browser_width, browser_height)
            
            if self.serial_conn is None:
                logger.error("Serial connection not available")
                return False
            
            # First move to position smoothly
            self._smooth_move_to(pc_x, pc_y)
            
            # Then send click command
            success = self.send_mouse_command("CLICK", pc_x, pc_y)
            
            if success:
                logger.info(f"Serial mouse click at PC coordinates: ({pc_x}, {pc_y})")
            else:
                logger.error("Serial mouse click failed")
                
            return success
        except Exception as e:
            logger.error(f"Failed to perform mouse click: {e}")
            return False
            
    def _smooth_move_to(self, target_x, target_y, duration=0.3):
        """Smoothly move mouse to target position"""
        try:
            # Calculate movement steps
            steps = 20  # Number of movement steps
            step_duration = duration / steps
            
            # Calculate step increments
            step_x = target_x / steps
            step_y = target_y / steps
            
            # Move in steps
            for i in range(steps + 1):
                current_x = int(step_x * i)
                current_y = int(step_y * i)
                
                # Send move command
                self.send_mouse_command("MOVE", current_x, current_y)
                time.sleep(step_duration)
                
        except Exception as e:
            logger.error(f"Failed to smooth move serial mouse: {e}")
            # Fallback to direct move
            self.send_mouse_command("MOVE", target_x, target_y)
            
    def move(self, browser_x, browser_y, browser_width, browser_height):
        """Move mouse cursor"""
        try:
            pc_x, pc_y = self.map_coordinates(browser_x, browser_y, browser_width, browser_height)
            return self.send_mouse_command("MOVE", pc_x, pc_y)
        except Exception as e:
            logger.error(f"Failed to move mouse: {e}")
            return False
            
    def close(self):
        """Close serial connection"""
        if self.serial_conn is not None:
            try:
                self.serial_conn.close()
                self.serial_conn = None
                logger.info("Serial connection closed")
            except Exception as e:
                logger.error(f"Failed to close serial connection: {e}")
