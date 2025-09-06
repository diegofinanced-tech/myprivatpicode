#!/usr/bin/env python3
"""
Keyboard Monitor for Raspberry Pi Remote Control
Monitors keyboard input for the unlock password
"""

import time
import logging
import threading
import requests

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class KeyboardMonitor:
    def __init__(self, password="yes1", server_url="http://localhost:8080"):
        self.password = password
        self.server_url = server_url
        self.typed_text = ""
        self.monitoring = False
        
    def start_monitoring(self):
        """Start monitoring keyboard input"""
        if self.monitoring:
            return
            
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_keyboard)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        logger.info("Keyboard monitoring started")
        
    def _monitor_keyboard(self):
        """Monitor keyboard input for password"""
        try:
            from pynput import keyboard
            
            def on_press(key):
                try:
                    if hasattr(key, 'char') and key.char:
                        self.typed_text += key.char
                        # Keep only last 20 characters
                        self.typed_text = self.typed_text[-20:]
                        
                        # Check if password is typed
                        if self.password in self.typed_text:
                            logger.info(f"Password '{self.password}' detected!")
                            self._unlock_server()
                            self.typed_text = ""  # Reset after unlock
                            
                except AttributeError:
                    pass
                    
            def on_release(key):
                if key == keyboard.Key.esc:
                    logger.info("Keyboard monitoring stopped (ESC pressed)")
                    return False
                    
            # Start listening
            with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
                listener.join()
                
        except ImportError:
            logger.error("pynput not available. Install with: pip install pynput")
            self._fallback_monitoring()
        except Exception as e:
            logger.error(f"Keyboard monitoring error: {e}")
            
    def _fallback_monitoring(self):
        """Fallback monitoring method"""
        logger.warning("Using fallback monitoring - less reliable")
        while self.monitoring:
            try:
                # This is a placeholder - in practice, you'd implement
                # a more sophisticated fallback method
                time.sleep(0.1)
            except Exception as e:
                logger.error(f"Fallback monitoring error: {e}")
                break
                
    def _unlock_server(self):
        """Send unlock request to server"""
        try:
            response = requests.post(
                f"{self.server_url}/unlock",
                json={"password": self.password},
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    logger.info("Server unlocked successfully!")
                else:
                    logger.warning(f"Server unlock failed: {data.get('message')}")
            else:
                logger.error(f"Server unlock request failed: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to communicate with server: {e}")
            
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
        logger.info("Keyboard monitoring stopped")

def main():
    """Main function"""
    print("Raspberry Pi Remote Control - Keyboard Monitor")
    print("=============================================")
    print("This program monitors keyboard input for the unlock password.")
    print("Type 'yes1' anywhere on the system to unlock the remote control.")
    print("Press ESC to stop monitoring.")
    print()
    
    monitor = KeyboardMonitor()
    
    try:
        monitor.start_monitoring()
        
        # Keep the main thread alive
        while monitor.monitoring:
            time.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("Stopping keyboard monitor...")
    finally:
        monitor.stop_monitoring()

if __name__ == '__main__':
    main()

