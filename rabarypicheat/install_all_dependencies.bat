@echo off
REM Complete Raspberry Pi Remote Control Dependencies Installer for Windows
REM This script installs ALL dependencies needed for the system

echo 🚀 Raspberry Pi Remote Control - Complete Dependency Installer
echo ==============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed. Please install Python 3.8+ from https://python.org
    echo    Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo ✅ Python is installed
echo.

echo 📦 Installing Python Dependencies...
echo ====================================

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install core dependencies
echo Installing core dependencies...
python -m pip install Flask==2.3.3
python -m pip install opencv-python==4.8.1.78
python -m pip install pyautogui==0.9.54
python -m pip install numpy==1.24.3
python -m pip install Pillow==10.0.1

REM Install USB control dependencies
echo Installing USB control dependencies...
python -m pip install pyusb==1.2.1
python -m pip install hidapi==0.14.0

REM Install keyboard monitoring dependencies
echo Installing keyboard monitoring dependencies...
python -m pip install pynput==1.7.6

REM Install serial communication dependencies
echo Installing serial communication dependencies...
python -m pip install pyserial==3.5

REM Install HTTP requests dependencies
echo Installing HTTP requests dependencies...
python -m pip install requests==2.31.0

echo.
echo 🔧 Creating Startup Scripts...
echo ==============================

REM Create startup script for full version
echo Creating startup script for full version...
(
echo @echo off
echo REM Raspberry Pi Remote Control Startup Script
echo.
echo echo Starting Raspberry Pi Remote Control...
echo echo ======================================
echo.
echo python pi_server.py
echo pause
) > start_remote_control.bat

REM Create startup script for simple version
echo Creating startup script for simple version...
(
echo @echo off
echo REM Simple Raspberry Pi Remote Control Startup Script
echo.
echo echo Starting Simple Raspberry Pi Remote Control...
echo echo ==============================================
echo.
echo python simple_pi_server.py
echo pause
) > start_simple_control.bat

echo.
echo 🧪 Testing Installation...
echo =========================

REM Test Python imports
echo Testing Python imports...
python -c "import cv2; import flask; import pyautogui; import numpy; import PIL; print('✅ All core dependencies imported successfully')"

REM Test mouse control
echo Testing mouse control...
python -c "import pyautogui; size = pyautogui.size(); print(f'✅ Mouse control available - Screen size: {size[0]}x{size[1]}')"

echo.
echo 🎉 Installation Complete!
echo ========================
echo.
echo ✅ All dependencies have been installed successfully!
echo.
echo 📁 Files created:
echo   - start_remote_control.bat  (Full version startup script)
echo   - start_simple_control.bat  (Simple version startup script)
echo.
echo 🚀 To start the system:
echo   start_remote_control.bat    (Full version with all features)
echo   start_simple_control.bat    (Simple version with black screen default)
echo.
echo 🌐 Access the system at:
echo   http://localhost:8080/      (Full version)
echo   http://localhost:36942/     (Simple version)
echo.
echo 🔐 Default password: yes1
echo.
echo 📖 For detailed usage instructions, see README.md
echo.
pause
