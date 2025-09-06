@echo off
REM Raspberry Pi Remote Control Server Startup Script for Windows

echo Starting Raspberry Pi Remote Control Server...
echo ==============================================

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
    echo Please run: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Get the local IP address
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /i "IPv4"') do (
    for /f "tokens=1" %%b in ("%%a") do (
        set PI_IP=%%b
        goto :found_ip
    )
)
:found_ip

echo Raspberry Pi IP: %PI_IP%
echo Web interface will be available at: http://%PI_IP%:8080
echo.

REM Start the server
echo Starting server...
echo Press Ctrl+C to stop
echo.

python pi_server.py

pause
