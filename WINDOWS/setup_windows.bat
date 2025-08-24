@echo off
REM Python Video Converter - Windows Setup Script
REM This script sets up everything needed to run the video converter on Windows

echo 🚀 Python Video Converter - Windows Setup
echo ==========================================
echo.

REM Check Python version
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python not found! Please install Python 3.8+ from https://python.org
    echo    Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo ✅ Python found
python --version

REM Check if we're in a virtual environment
python -c "import sys; exit(0 if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix) else 1)" >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo 📦 Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ❌ Failed to create virtual environment
        pause
        exit /b 1
    )
    
    echo ✅ Virtual environment created
    echo 🔄 Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo ✅ Already in virtual environment
)

REM Install Python dependencies
echo.
echo 📚 Installing Python dependencies...
python -m pip install --upgrade pip
if exist requirements.txt (
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo ❌ Failed to install core dependencies
        pause
        exit /b 1
    )
    echo ✅ Core dependencies installed
)

REM Install GUI dependencies
if exist requirements-gui.txt (
    echo 🖥️  Installing GUI dependencies...
    pip install -r requirements-gui.txt
    if %errorlevel% neq 0 (
        echo ⚠️  GUI dependencies failed, but continuing...
        echo    You can try installing manually: pip install -r requirements-gui.txt
    ) else (
        echo ✅ GUI dependencies installed
    )
)

REM Install package in development mode
echo 🔧 Installing package in development mode...
pip install -e .
if %errorlevel% neq 0 (
    echo ❌ Failed to install package
    pause
    exit /b 1
)
echo ✅ Package installed

REM Check system dependencies
echo.
echo 🔧 Checking system dependencies...
python -c "from src.utils.system_check import check_system_dependencies; check_system_dependencies(auto_install=False)"

REM Create launcher scripts
echo.
echo 📝 Creating launcher scripts...

REM GUI Launcher
echo @echo off > launch_gui.bat
echo REM Python Video Converter GUI Launcher >> launch_gui.bat
echo call venv\Scripts\activate.bat >> launch_gui.bat
echo python src/gui_launcher.py >> launch_gui.bat
echo pause >> launch_gui.bat

REM CLI Launcher  
echo @echo off > launch_cli.bat
echo REM Python Video Converter CLI Launcher >> launch_cli.bat
echo call venv\Scripts\activate.bat >> launch_cli.bat
echo python -m src.cli %%* >> launch_cli.bat

echo ✅ Launcher scripts created:
echo    launch_gui.bat  - Start GUI interface
echo    launch_cli.bat  - CLI access (launch_cli.bat --help)

REM Run installation test
echo.
echo 🧪 Running installation test...
python test_installation.py
if %errorlevel% neq 0 (
    echo ⚠️  Some tests failed, but setup is mostly complete
) else (
    echo ✅ All tests passed!
)

echo.
echo 🎉 Setup Complete!
echo ==================
echo.
echo 🚀 Ready to convert videos!
echo.
echo 🖥️  GUI Interface:
echo    Double-click: launch_gui.bat
echo    Or run: python src/gui_launcher.py
echo.
echo 💻 Command Line:
echo    launch_cli.bat formats
echo    launch_cli.bat deps --install
echo    launch_cli.bat gif input.mp4 --fps 15
echo.
echo 🔧 Dependency Management:
echo    launch_cli.bat deps                    - Check dependencies
echo    launch_cli.bat deps --install          - Auto-install
echo    launch_cli.bat deps --create-script    - Create installer
echo.
echo 📁 Working Directory: %CD%
echo.
echo 🎬 Happy converting! 🎬
echo.
pause
