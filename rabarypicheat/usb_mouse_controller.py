#!/usr/bin/env python3
"""
USB HID Mouse Controller for Raspberry Pi
Emulates a USB mouse device to control Windows PC
"""

import os
import struct
import time
import logging

logger = logging.getLogger(__name__)

class USBHIDMouse:
    def __init__(self):
        """Initialize USB HID mouse emulation"""
        self.device_path = "/dev/hidg0"  # USB gadget HID device
        self.pc_width = 1920  # Default resolution
        self.pc_height = 1080
        self.device_fd = None
        
        # Try to open the USB HID device
        self._open_device()
        
    def _open_device(self):
        """Open the USB HID device for writing"""
        try:
            if os.path.exists(self.device_path):
                self.device_fd = os.open(self.device_path, os.O_WRONLY)
                logger.info(f"USB HID device opened: {self.device_path}")
                return True
            else:
                logger.warning(f"USB HID device not found: {self.device_path}")
                logger.info("Make sure USB gadget is enabled (run setup_usb_gadget.sh)")
                return False
        except Exception as e:
            logger.error(f"Failed to open USB HID device: {e}")
            return False
            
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
        
    def send_mouse_report(self, buttons, x, y, wheel=0):
        """Send HID mouse report via USB"""
        if self.device_fd is None:
            logger.error("USB HID device not available")
            return False
            
        try:
            # HID mouse report format: [buttons, x, y, wheel]
            # Convert absolute coordinates to relative movement
            # For now, we'll use relative movement (simpler)
            report = struct.pack('BBBB', buttons, x, y, wheel)
            
            # Send report to USB device
            os.write(self.device_fd, report)
            return True
        except Exception as e:
            logger.error(f"Failed to send USB mouse report: {e}")
            return False
            
    def move_mouse(self, x, y):
        """Move mouse to absolute coordinates (simplified)"""
        if self.device_fd is None:
            return False
            
        try:
            # For absolute positioning, we need to calculate relative movement
            # This is a simplified approach - in practice, you'd track current position
            buttons = 0x00  # No buttons pressed
            wheel = 0x00    # No wheel movement
            
            # Send relative movement (this is a simplified version)
            # In a real implementation, you'd track current position and calculate delta
            report = struct.pack('BBBB', buttons, x, y, wheel)
            os.write(self.device_fd, report)
            return True
        except Exception as e:
            logger.error(f"Failed to move mouse: {e}")
            return False
            
    def click(self, browser_x, browser_y, browser_width, browser_height):
        """Perform mouse click on Windows PC with smooth movement"""
        try:
            pc_x, pc_y = self.map_coordinates(browser_x, browser_y, browser_width, browser_height)
            
            if self.device_fd is None:
                logger.error("USB HID device not available, cannot perform click")
                return False
            
            # Smoothly move mouse to target position
            self._smooth_move_to(pc_x, pc_y)
            
            # Send mouse down and up events
            success = True
            
            # Left button down
            success &= self.send_mouse_report(0x01, 0, 0, 0)
            time.sleep(0.01)  # Short delay
            
            # Button up
            success &= self.send_mouse_report(0x00, 0, 0, 0)
            
            if success:
                logger.info(f"USB HID click at PC coordinates: ({pc_x}, {pc_y})")
            else:
                logger.error("USB HID click failed")
                
            return success
        except Exception as e:
            logger.error(f"Failed to perform mouse click: {e}")
            return False
            
    def _smooth_move_to(self, target_x, target_y, duration=0.3):
        """Smoothly move mouse to target position using relative movements"""
        try:
            # For USB HID, we need to use relative movements
            # This is a simplified version - in practice, you'd track current position
            # and calculate relative movements
            
            # Calculate movement distance
            move_x = target_x - 960  # Assume center as starting point
            move_y = target_y - 540
            
            # Limit movement per step
            max_step = 10
            steps = max(1, int(max(abs(move_x), abs(move_y)) / max_step))
            
            step_x = move_x / steps
            step_y = move_y / steps
            step_duration = duration / steps
            
            # Move in steps
            for i in range(steps):
                # Convert to relative movement (clamp to -127 to 127)
                rel_x = max(-127, min(127, int(step_x)))
                rel_y = max(-127, min(127, int(step_y)))
                
                # Send relative movement
                self.send_mouse_report(0x00, rel_x, rel_y, 0)
                time.sleep(step_duration)
                
        except Exception as e:
            logger.error(f"Failed to smooth move USB HID mouse: {e}")
            
    def close(self):
        """Close the USB HID device"""
        if self.device_fd is not None:
            try:
                os.close(self.device_fd)
                self.device_fd = None
                logger.info("USB HID device closed")
            except Exception as e:
                logger.error(f"Failed to close USB HID device: {e}")

# Alternative implementation using pyusb (if USB gadget is not available)
class PyUSBMouse:
    def __init__(self):
        """Initialize PyUSB mouse emulation"""
        try:
            import usb.core
            import usb.util
            self.usb = usb.core
            self.util = usb.util
            self.device = None
            self._find_device()
        except ImportError:
            logger.error("pyusb not available, install with: pip install pyusb")
            self.device = None
            
    def _find_device(self):
        """Find USB HID device"""
        try:
            # Look for HID devices
            devices = self.usb.core.find(find_all=True, bDeviceClass=0)
            for device in devices:
                if device.bDeviceClass == 0:  # HID device
                    self.device = device
                    logger.info(f"Found USB HID device: {device}")
                    break
        except Exception as e:
            logger.error(f"Failed to find USB HID device: {e}")
            
    def click(self, browser_x, browser_y, browser_width, browser_height):
        """Perform mouse click using PyUSB"""
        if self.device is None:
            logger.error("USB HID device not available")
            return False
            
        try:
            # This would require specific USB HID device implementation
            # For now, return False to use fallback
            logger.warning("PyUSB mouse click not implemented, using fallback")
            return False
        except Exception as e:
            logger.error(f"PyUSB mouse click failed: {e}")
            return False
