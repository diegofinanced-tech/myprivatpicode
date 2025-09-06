#!/usr/bin/env python3
"""
Test script to verify Raspberry Pi Remote Control setup
"""

import sys
import subprocess
import importlib

def test_python_version():
    """Test if Python version is compatible"""
    print("Testing Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 6):
        print(f"❌ Python {version.major}.{version.minor} is too old. Need Python 3.6+")
        return False
    else:
        print(f"✅ Python {version.major}.{version.minor} is compatible")
        return True

def test_imports():
    """Test if required packages can be imported"""
    print("\nTesting required packages...")
    packages = ['cv2', 'flask', 'pyautogui', 'numpy', 'PIL']
    all_good = True
    
    for package in packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package} imported successfully")
        except ImportError as e:
            print(f"❌ {package} import failed: {e}")
            all_good = False
    
    return all_good

def test_video_device():
    """Test if video capture device is available"""
    print("\nTesting video capture device...")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✅ Video capture device /dev/video0 is accessible")
            cap.release()
            return True
        else:
            print("❌ Video capture device /dev/video0 is not accessible")
            return False
    except Exception as e:
        print(f"❌ Video capture test failed: {e}")
        return False

def test_mouse_control():
    """Test if mouse control is available"""
    print("\nTesting mouse control...")
    try:
        import pyautogui
        size = pyautogui.size()
        print(f"✅ Mouse control available. Screen size: {size[0]}x{size[1]}")
        return True
    except Exception as e:
        print(f"❌ Mouse control test failed: {e}")
        return False

def test_network():
    """Test network connectivity"""
    print("\nTesting network...")
    try:
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1)
        result = s.connect_ex(('127.0.0.1', 8080))
        s.close()
        if result == 0:
            print("⚠️  Port 8080 is already in use")
            return False
        else:
            print("✅ Port 8080 is available")
            return True
    except Exception as e:
        print(f"❌ Network test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Raspberry Pi Remote Control Setup Test")
    print("=====================================")
    
    tests = [
        test_python_version,
        test_imports,
        test_video_device,
        test_mouse_control,
        test_network
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("Test Results:")
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! Your setup is ready.")
        print("\nTo start the server:")
        print("  python3 pi_server.py")
        print("  or")
        print("  ./start_server.sh")
    else:
        print("❌ Some tests failed. Please check the issues above.")
        print("\nCommon solutions:")
        print("1. Install missing packages: pip3 install -r requirements.txt")
        print("2. Check video device: ls /dev/video*")
        print("3. Add user to video group: sudo usermod -a -G video $USER")
        print("4. Add user to input group: sudo usermod -a -G input $USER")
        print("5. Log out and back in after group changes")
    
    return passed == total

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
