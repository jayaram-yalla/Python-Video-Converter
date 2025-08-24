@echo off
REM Python Video Converter GUI Launcher for Windows
REM This script activates the virtual environment and launches the GUI

echo 🚀 Starting Python Video Converter GUI...

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo ❌ Virtual environment not found!
    echo Please run setup_windows.bat first to set up the environment.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if activation was successful
python -c "import sys; exit(0 if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix) else 1)" >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Failed to activate virtual environment
    echo Please run setup_windows.bat to fix the installation.
    pause
    exit /b 1
)

echo ✅ Virtual environment activated

REM Launch GUI
python src/gui_launcher.py

echo.
echo 👋 GUI closed. Press any key to exit...
pause
