@echo off
REM Simple Raspberry Pi Remote Control Server Startup Script

echo Starting Simple Raspberry Pi Remote Control Server...
echo ==================================================

REM Check if Python 3 is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python 3 is not installed or not in PATH.
    echo Please install Python 3 and add it to your PATH.
    pause
    exit /b 1
)

REM Check if required packages are installed
echo Checking dependencies...
python -c "import cv2, flask, pyautogui, numpy" >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Required Python packages are not installed.
    echo Please run: pip install -r simple_requirements.txt
    pause
    exit /b 1
)

echo.
echo Simple Pi Remote Control Server
echo ===============================
echo.
echo Features:
echo - Shows black screen by default (looks broken)
echo - Enter password 'yes1' to unlock
echo - Smooth mouse movement
echo - Runs on http://localhost:36942/
echo.
echo Starting server...
echo Press Ctrl+C to stop
echo.

python simple_pi_server.py

pause
