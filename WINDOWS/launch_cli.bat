@echo off
REM Python Video Converter CLI Launcher for Windows
REM This script activates the virtual environment and runs CLI commands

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

REM Run CLI with all arguments passed through
python -m src.cli %*

REM If no arguments provided, show help and wait
if "%1"=="" (
    echo.
    echo 💡 Examples:
    echo    launch_cli.bat formats
    echo    launch_cli.bat deps --install
    echo    launch_cli.bat info video.mp4
    echo    launch_cli.bat gif video.mp4 --fps 15
    echo.
    pause
)
