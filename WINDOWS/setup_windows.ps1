# Python Video Converter - Windows PowerShell Setup Script
# This script sets up everything needed to run the video converter on Windows

param(
    [switch]$InstallDeps,
    [switch]$SkipTests
)

Write-Host "🚀 Python Video Converter - Windows Setup" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Function to check if command exists
function Test-Command {
    param($Command)
    try {
        Get-Command $Command -ErrorAction Stop | Out-Null
        return $true
    } catch {
        return $false
    }
}

# Function to check Python version
function Test-PythonVersion {
    try {
        $version = python --version 2>&1
        if ($version -match "Python (\d+)\.(\d+)") {
            $major = [int]$matches[1]
            $minor = [int]$matches[2]
            if ($major -eq 3 -and $minor -ge 8) {
                return $true
            }
        }
        return $false
    } catch {
        return $false
    }
}

# Check Python
if (-not (Test-Command "python")) {
    Write-Host "❌ Python not found! Please install Python 3.8+ from https://python.org" -ForegroundColor Red
    Write-Host "   Make sure to check 'Add Python to PATH' during installation" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

if (-not (Test-PythonVersion)) {
    Write-Host "❌ Python 3.8+ required! Current version:" -ForegroundColor Red
    python --version
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "✅ Python found" -ForegroundColor Green
python --version

# Check if we're in a virtual environment
$inVenv = $false
try {
    $result = python -c "import sys; exit(0 if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix) else 1)" 2>$null
    $inVenv = $LASTEXITCODE -eq 0
} catch {}

if (-not $inVenv) {
    Write-Host ""
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to create virtual environment" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
    
    Write-Host "✅ Virtual environment created" -ForegroundColor Green
    Write-Host "🔄 Activating virtual environment..." -ForegroundColor Yellow
    
    # Activate virtual environment
    & ".\venv\Scripts\Activate.ps1"
} else {
    Write-Host "✅ Already in virtual environment" -ForegroundColor Green
}

# Install Python dependencies
Write-Host ""
Write-Host "📚 Installing Python dependencies..." -ForegroundColor Yellow
python -m pip install --upgrade pip | Out-Null

if (Test-Path "requirements.txt") {
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to install core dependencies" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
    Write-Host "✅ Core dependencies installed" -ForegroundColor Green
}

# Install GUI dependencies
if (Test-Path "requirements-gui.txt") {
    Write-Host "🖥️  Installing GUI dependencies..." -ForegroundColor Yellow
    pip install -r requirements-gui.txt 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "⚠️  GUI dependencies failed, but continuing..." -ForegroundColor Yellow
        Write-Host "   You can try installing manually: pip install -r requirements-gui.txt" -ForegroundColor Gray
    } else {
        Write-Host "✅ GUI dependencies installed" -ForegroundColor Green
    }
}

# Install package in development mode
Write-Host "🔧 Installing package in development mode..." -ForegroundColor Yellow
pip install -e . | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to install package" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host "✅ Package installed" -ForegroundColor Green

# Check system dependencies
Write-Host ""
Write-Host "🔧 Checking system dependencies..." -ForegroundColor Yellow

if ($InstallDeps) {
    python -c "from src.utils.system_check import check_system_dependencies; check_system_dependencies(auto_install=True)"
} else {
    python -c "from src.utils.system_check import check_system_dependencies; check_system_dependencies(auto_install=False)"
}

# Create launcher scripts
Write-Host ""
Write-Host "📝 Creating launcher scripts..." -ForegroundColor Yellow

# PowerShell GUI Launcher
@"
# Python Video Converter GUI Launcher (PowerShell)
Write-Host "🚀 Starting Python Video Converter GUI..." -ForegroundColor Cyan

if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run setup_windows.ps1 first to set up the environment." -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

& ".\venv\Scripts\Activate.ps1"
python src/gui_launcher.py

Write-Host ""
Write-Host "👋 GUI closed. Press any key to exit..." -ForegroundColor Gray
Read-Host
"@ | Out-File -FilePath "launch_gui.ps1" -Encoding UTF8

# PowerShell CLI Launcher
@"
# Python Video Converter CLI Launcher (PowerShell)
param([Parameter(ValueFromRemainingArguments)][string[]]`$Arguments)

if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run setup_windows.ps1 first to set up the environment." -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

& ".\venv\Scripts\Activate.ps1"

if (`$Arguments) {
    python -m src.cli @Arguments
} else {
    python -m src.cli --help
    Write-Host ""
    Write-Host "💡 Examples:" -ForegroundColor Yellow
    Write-Host "   .\launch_cli.ps1 formats" -ForegroundColor Gray
    Write-Host "   .\launch_cli.ps1 deps --install" -ForegroundColor Gray
    Write-Host "   .\launch_cli.ps1 info video.mp4" -ForegroundColor Gray
    Write-Host "   .\launch_cli.ps1 gif video.mp4 --fps 15" -ForegroundColor Gray
    Write-Host ""
    Read-Host "Press Enter to exit"
}
"@ | Out-File -FilePath "launch_cli.ps1" -Encoding UTF8

Write-Host "✅ PowerShell launcher scripts created:" -ForegroundColor Green
Write-Host "   launch_gui.ps1  - Start GUI interface" -ForegroundColor Gray
Write-Host "   launch_cli.ps1  - CLI access (.\launch_cli.ps1 --help)" -ForegroundColor Gray

# Run installation test
if (-not $SkipTests) {
    Write-Host ""
    Write-Host "🧪 Running installation test..." -ForegroundColor Yellow
    python test_installation.py
    if ($LASTEXITCODE -ne 0) {
        Write-Host "⚠️  Some tests failed, but setup is mostly complete" -ForegroundColor Yellow
    } else {
        Write-Host "✅ All tests passed!" -ForegroundColor Green
    }
}

Write-Host ""
Write-Host "🎉 Setup Complete!" -ForegroundColor Green
Write-Host "=================" -ForegroundColor Green
Write-Host ""
Write-Host "🚀 Ready to convert videos!" -ForegroundColor Cyan
Write-Host ""
Write-Host "🖥️  GUI Interface:" -ForegroundColor Yellow
Write-Host "   PowerShell: .\launch_gui.ps1" -ForegroundColor Gray
Write-Host "   Batch:      launch_gui.bat" -ForegroundColor Gray
Write-Host "   Direct:     python src/gui_launcher.py" -ForegroundColor Gray
Write-Host ""
Write-Host "💻 Command Line:" -ForegroundColor Yellow
Write-Host "   .\launch_cli.ps1 formats" -ForegroundColor Gray
Write-Host "   .\launch_cli.ps1 deps --install" -ForegroundColor Gray
Write-Host "   .\launch_cli.ps1 gif input.mp4 --fps 15" -ForegroundColor Gray
Write-Host ""
Write-Host "🔧 Dependency Management:" -ForegroundColor Yellow
Write-Host "   .\launch_cli.ps1 deps                    # Check dependencies" -ForegroundColor Gray
Write-Host "   .\launch_cli.ps1 deps --install          # Auto-install" -ForegroundColor Gray
Write-Host "   .\launch_cli.ps1 deps --create-script    # Create installer" -ForegroundColor Gray
Write-Host ""
Write-Host "📁 Working Directory: $PWD" -ForegroundColor Gray
Write-Host ""
Write-Host "🎬 Happy converting! 🎬" -ForegroundColor Cyan
Write-Host ""

if (-not $SkipTests) {
    Read-Host "Press Enter to exit"
}
