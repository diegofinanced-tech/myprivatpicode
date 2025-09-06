@echo off
REM Cleanup Redundant Files Script for Windows
REM Removes duplicate, outdated, and unnecessary files

echo 🧹 Cleaning up redundant files...
echo =================================

REM Remove duplicate/outdated files
echo Removing duplicate template files...
del /f /q templates\lolhtmlpihack.html 2>nul

echo Removing development artifacts...
del /f /q CURSOR_PROMPT.txt 2>nul

echo Removing redundant setup scripts...
del /f /q setup_mouse_control.sh 2>nul

echo Removing old startup scripts...
del /f /q start_server.sh 2>nul
del /f /q start_server.bat 2>nul
del /f /q start_simple_server.sh 2>nul
del /f /q start_simple_server.bat 2>nul

echo Removing redundant requirements files...
del /f /q requirements.txt 2>nul
del /f /q simple_requirements.txt 2>nul

echo ✅ Cleanup complete!
echo.
echo 📁 Remaining files:
echo   - pi_server.py                    (Main server)
echo   - simple_pi_server.py             (Simple server)
echo   - requirements_complete.txt       (All dependencies)
echo   - install_all_dependencies.sh     (Linux installer)
echo   - install_all_dependencies.bat    (Windows installer)
echo   - start_remote_control.sh         (Linux startup)
echo   - start_simple_control.sh         (Linux simple startup)
echo   - start_remote_control.bat        (Windows startup)
echo   - start_simple_control.bat        (Windows simple startup)
echo   - templates\                      (Web interfaces)
echo   - usb_mouse_controller.py         (USB mouse control)
echo   - serial_mouse_controller.py      (Serial mouse control)
echo   - windows_mouse_receiver.py       (Windows receiver)
echo   - keyboard_monitor.py             (Keyboard monitoring)
echo   - test_setup.py                   (Setup verification)
echo   - setup_usb_gadget.sh             (USB gadget setup)
echo   - README.md                       (Documentation)
echo   - QUICK_START.md                  (Quick start guide)
echo   - INSTALL_INSTRUCTIONS.md         (Install instructions)
echo.
echo 🎉 Project is now clean and organized!
pause
