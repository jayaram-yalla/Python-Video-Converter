"""System check utilities for FFmpeg and other dependencies."""

import os
import platform
import subprocess
import sys
from typing import Dict, List, Tuple, Optional
from pathlib import Path


class SystemChecker:
    """Check and install system dependencies."""
    
    def __init__(self):
        self.system = platform.system().lower()
        self.architecture = platform.machine().lower()
        self.is_arm64 = 'arm' in self.architecture or 'aarch64' in self.architecture
        
    def check_all_dependencies(self, install_missing: bool = True) -> Dict[str, bool]:
        """Check all required dependencies."""
        print("🔍 Checking system dependencies...")
        
        results = {
            'ffmpeg': self.check_ffmpeg(install_missing),
            'gifsicle': self.check_gifsicle(install_missing)
        }
        
        # Summary
        missing = [name for name, available in results.items() if not available]
        if missing:
            print(f"❌ Missing dependencies: {', '.join(missing)}")
            if install_missing:
                print("💡 Run with install_missing=True to auto-install")
        else:
            print("✅ All dependencies available!")
        
        return results
    
    def check_ffmpeg(self, auto_install: bool = False) -> bool:
        """Check FFmpeg availability and optionally install."""
        print("🎬 Checking FFmpeg...")
        
        if self._is_command_available('ffmpeg'):
            version = self._get_ffmpeg_version()
            print(f"✅ FFmpeg found: {version}")
            return True
        
        print("❌ FFmpeg not found")
        
        if auto_install:
            print("📦 Attempting to install FFmpeg...")
            return self._install_ffmpeg()
        else:
            self._show_ffmpeg_install_instructions()
            return False
    
    def check_gifsicle(self, auto_install: bool = False) -> bool:
        """Check Gifsicle availability and optionally install."""
        print("🖼️  Checking Gifsicle (for GIF optimization)...")
        
        if self._is_command_available('gifsicle'):
            version = self._get_gifsicle_version()
            print(f"✅ Gifsicle found: {version}")
            return True
        
        print("⚠️  Gifsicle not found (optional - GIF compression will be disabled)")
        
        if auto_install:
            print("📦 Attempting to install Gifsicle...")
            return self._install_gifsicle()
        else:
            self._show_gifsicle_install_instructions()
            return False
    
    def _is_command_available(self, command: str) -> bool:
        """Check if a command is available in PATH."""
        try:
            if command == 'ffmpeg':
                # FFmpeg uses single dash for version
                result = subprocess.run(
                    [command, '-version'], 
                    capture_output=True, 
                    check=True,
                    timeout=5
                )
            else:
                # Most other commands use double dash
                result = subprocess.run(
                    [command, '--version'], 
                    capture_output=True, 
                    check=True,
                    timeout=5
                )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def _get_ffmpeg_version(self) -> str:
        """Get FFmpeg version string."""
        try:
            result = subprocess.run(
                ['ffmpeg', '-version'], 
                capture_output=True, 
                text=True,
                timeout=5
            )
            first_line = result.stdout.split('\n')[0]
            return first_line.replace('ffmpeg version ', '')
        except Exception:
            return "unknown version"
    
    def _get_gifsicle_version(self) -> str:
        """Get Gifsicle version string."""
        try:
            result = subprocess.run(
                ['gifsicle', '--version'], 
                capture_output=True, 
                text=True,
                timeout=5
            )
            return result.stdout.strip().split('\n')[0]
        except Exception:
            return "unknown version"
    
    def _install_ffmpeg(self) -> bool:
        """Attempt to install FFmpeg automatically."""
        if self.system == 'darwin':  # macOS
            return self._install_with_homebrew('ffmpeg')
        elif self.system == 'linux':
            return self._install_with_apt('ffmpeg') or self._install_with_yum('ffmpeg')
        elif self.system == 'windows':
            return self._install_ffmpeg_windows()
        else:
            print(f"❌ Automatic installation not supported for {self.system}")
            return False
    
    def _install_gifsicle(self) -> bool:
        """Attempt to install Gifsicle automatically."""
        if self.system == 'darwin':  # macOS
            return self._install_with_homebrew('gifsicle')
        elif self.system == 'linux':
            return self._install_with_apt('gifsicle') or self._install_with_yum('gifsicle')
        elif self.system == 'windows':
            print("⚠️  Gifsicle auto-install not available on Windows")
            print("   You can download from: https://www.lcdf.org/gifsicle/")
            return False
        else:
            print(f"❌ Automatic installation not supported for {self.system}")
            return False
    
    def _install_with_homebrew(self, package: str) -> bool:
        """Install package using Homebrew (macOS)."""
        if not self._is_command_available('brew'):
            print("❌ Homebrew not found. Please install Homebrew first:")
            print("   /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"")
            return False
        
        try:
            print(f"📦 Installing {package} with Homebrew...")
            result = subprocess.run(
                ['brew', 'install', package],
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes timeout
            )
            
            if result.returncode == 0:
                print(f"✅ {package} installed successfully with Homebrew")
                return True
            else:
                print(f"❌ Failed to install {package}: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print(f"❌ Installation of {package} timed out")
            return False
        except Exception as e:
            print(f"❌ Error installing {package}: {e}")
            return False
    
    def _install_with_apt(self, package: str) -> bool:
        """Install package using apt (Debian/Ubuntu)."""
        if not self._is_command_available('apt'):
            return False
        
        try:
            print(f"📦 Installing {package} with apt...")
            # Update package list first
            subprocess.run(['sudo', 'apt', 'update'], check=True, timeout=120)
            
            # Install package
            result = subprocess.run(
                ['sudo', 'apt', 'install', '-y', package],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode == 0:
                print(f"✅ {package} installed successfully with apt")
                return True
            else:
                print(f"❌ Failed to install {package}: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print(f"❌ Installation of {package} timed out")
            return False
        except Exception as e:
            print(f"❌ Error installing {package}: {e}")
            return False
    
    def _install_with_yum(self, package: str) -> bool:
        """Install package using yum (RedHat/CentOS)."""
        if not self._is_command_available('yum'):
            return False
        
        try:
            print(f"📦 Installing {package} with yum...")
            result = subprocess.run(
                ['sudo', 'yum', 'install', '-y', package],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode == 0:
                print(f"✅ {package} installed successfully with yum")
                return True
            else:
                print(f"❌ Failed to install {package}: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ Error installing {package}: {e}")
            return False
    
    def _install_ffmpeg_windows(self) -> bool:
        """Install FFmpeg on Windows using various methods."""
        print("📦 Installing FFmpeg on Windows...")
        
        # Try Chocolatey first
        if self._install_with_chocolatey('ffmpeg'):
            return True
        
        # Try Scoop
        if self._install_with_scoop('ffmpeg'):
            return True
        
        # Try winget
        if self._install_with_winget('ffmpeg'):
            return True
        
        # Manual download as fallback
        return self._download_ffmpeg_windows()
    
    def _install_with_chocolatey(self, package: str) -> bool:
        """Install package using Chocolatey (Windows)."""
        if not self._is_command_available('choco'):
            print("⚠️  Chocolatey not found. Install from: https://chocolatey.org/install")
            return False
        
        try:
            print(f"📦 Installing {package} with Chocolatey...")
            result = subprocess.run(
                ['choco', 'install', package, '-y'],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode == 0:
                print(f"✅ {package} installed successfully with Chocolatey")
                return True
            else:
                print(f"❌ Failed to install {package}: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ Error installing {package}: {e}")
            return False
    
    def _install_with_scoop(self, package: str) -> bool:
        """Install package using Scoop (Windows)."""
        if not self._is_command_available('scoop'):
            print("⚠️  Scoop not found. Install from: https://scoop.sh/")
            return False
        
        try:
            print(f"📦 Installing {package} with Scoop...")
            result = subprocess.run(
                ['scoop', 'install', package],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode == 0:
                print(f"✅ {package} installed successfully with Scoop")
                return True
            else:
                print(f"❌ Failed to install {package}: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ Error installing {package}: {e}")
            return False
    
    def _install_with_winget(self, package: str) -> bool:
        """Install package using winget (Windows)."""
        if not self._is_command_available('winget'):
            print("⚠️  winget not found (requires Windows 10 1809+)")
            return False
        
        try:
            print(f"📦 Installing {package} with winget...")
            # Use FFmpeg package ID for winget
            package_id = 'Gyan.FFmpeg' if package == 'ffmpeg' else package
            result = subprocess.run(
                ['winget', 'install', package_id, '--accept-package-agreements', '--accept-source-agreements'],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode == 0:
                print(f"✅ {package} installed successfully with winget")
                return True
            else:
                print(f"❌ Failed to install {package}: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ Error installing {package}: {e}")
            return False
    
    def _download_ffmpeg_windows(self) -> bool:
        """Download and setup FFmpeg on Windows."""
        import urllib.request
        import zipfile
        import tempfile
        
        try:
            print("📥 Downloading FFmpeg for Windows...")
            
            # Create temp directory
            with tempfile.TemporaryDirectory() as temp_dir:
                # Download FFmpeg
                ffmpeg_url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
                zip_path = os.path.join(temp_dir, "ffmpeg.zip")
                
                print("   Downloading... (this may take a few minutes)")
                urllib.request.urlretrieve(ffmpeg_url, zip_path)
                
                # Extract to C:\ffmpeg
                extract_path = "C:\\ffmpeg"
                print(f"   Extracting to {extract_path}...")
                
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    # Find the ffmpeg folder in the zip
                    names = zip_ref.namelist()
                    ffmpeg_folder = next((name for name in names if name.endswith('/bin/') and 'ffmpeg' in name), None)
                    
                    if ffmpeg_folder:
                        # Extract just the bin folder contents
                        bin_folder = ffmpeg_folder.replace('/bin/', '')
                        for member in zip_ref.namelist():
                            if member.startswith(bin_folder + '/bin/'):
                                # Remove the nested folder structure
                                target_name = member.replace(bin_folder + '/bin/', '')
                                if target_name:  # Skip directory entries
                                    source = zip_ref.open(member)
                                    target_path = os.path.join(extract_path, 'bin', target_name)
                                    os.makedirs(os.path.dirname(target_path), exist_ok=True)
                                    with open(target_path, 'wb') as target:
                                        target.write(source.read())
                                    source.close()
                
                # Add to PATH
                self._add_to_windows_path(f"{extract_path}\\bin")
                
                print("✅ FFmpeg downloaded and installed successfully!")
                print("⚠️  Please restart your command prompt to use FFmpeg")
                return True
                
        except Exception as e:
            print(f"❌ Failed to download FFmpeg: {e}")
            print("   Please download manually from: https://ffmpeg.org/download.html")
            return False
    
    def _add_to_windows_path(self, path: str) -> None:
        """Add a path to Windows PATH environment variable."""
        try:
            import winreg
            
            # Open the Environment key
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment', 0, winreg.KEY_ALL_ACCESS) as key:
                try:
                    # Get current PATH
                    current_path, _ = winreg.QueryValueEx(key, 'PATH')
                except FileNotFoundError:
                    current_path = ''
                
                # Add new path if not already present
                if path not in current_path:
                    new_path = f"{current_path};{path}" if current_path else path
                    winreg.SetValueEx(key, 'PATH', 0, winreg.REG_EXPAND_SZ, new_path)
                    print(f"✅ Added {path} to PATH")
                else:
                    print(f"ℹ️  {path} already in PATH")
                    
        except Exception as e:
            print(f"⚠️  Could not add to PATH automatically: {e}")
            print(f"   Please manually add {path} to your PATH environment variable")
    
    def _show_ffmpeg_install_instructions(self):
        """Show manual installation instructions for FFmpeg."""
        print("\n💡 Manual FFmpeg Installation:")
        
        if self.system == 'darwin':  # macOS
            print("   Using Homebrew (recommended):")
            print("   brew install ffmpeg")
            print("\n   Using MacPorts:")
            print("   sudo port install ffmpeg")
            
        elif self.system == 'linux':
            print("   Ubuntu/Debian:")
            print("   sudo apt update && sudo apt install ffmpeg")
            print("\n   CentOS/RHEL:")
            print("   sudo yum install ffmpeg")
            print("   # or for newer versions:")
            print("   sudo dnf install ffmpeg")
            
        elif self.system == 'windows':
            print("   1. Download from: https://ffmpeg.org/download.html")
            print("   2. Extract to C:\\ffmpeg")
            print("   3. Add C:\\ffmpeg\\bin to PATH")
            
        print(f"\n   Or visit: https://ffmpeg.org/download.html")
    
    def _show_gifsicle_install_instructions(self):
        """Show manual installation instructions for Gifsicle."""
        print("\n💡 Manual Gifsicle Installation (optional):")
        
        if self.system == 'darwin':  # macOS
            print("   brew install gifsicle")
            
        elif self.system == 'linux':
            print("   Ubuntu/Debian:")
            print("   sudo apt install gifsicle")
            print("\n   CentOS/RHEL:")
            print("   sudo yum install gifsicle")
            
        elif self.system == 'windows':
            print("   Download from: https://www.lcdf.org/gifsicle/")
            
    def create_dependency_installer_script(self):
        """Create a script to install dependencies."""
        script_content = self._get_installer_script_content()
        
        if self.system == 'windows':
            script_path = Path('install_dependencies.bat')
        else:
            script_path = Path('install_dependencies.sh')
        
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        if self.system != 'windows':
            os.chmod(script_path, 0o755)  # Make executable
        
        print(f"📝 Created dependency installer: {script_path}")
        print(f"   Run: ./{script_path}")
        
        return script_path
    
    def _get_installer_script_content(self) -> str:
        """Get content for dependency installer script."""
        if self.system == 'darwin':  # macOS
            return '''#!/bin/bash
# FFmpeg and Gifsicle installer for macOS

echo "🍎 Installing dependencies on macOS..."

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "📦 Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# Install FFmpeg
echo "🎬 Installing FFmpeg..."
brew install ffmpeg

# Install Gifsicle
echo "🖼️  Installing Gifsicle..."
brew install gifsicle

echo "✅ Installation complete!"
echo "🚀 You can now run the Python Video Converter"
'''
        
        elif self.system == 'linux':
            return '''#!/bin/bash
# FFmpeg and Gifsicle installer for Linux

echo "🐧 Installing dependencies on Linux..."

# Detect package manager
if command -v apt &> /dev/null; then
    echo "📦 Using apt package manager..."
    sudo apt update
    sudo apt install -y ffmpeg gifsicle
elif command -v yum &> /dev/null; then
    echo "📦 Using yum package manager..."
    sudo yum install -y ffmpeg gifsicle
elif command -v dnf &> /dev/null; then
    echo "📦 Using dnf package manager..."
    sudo dnf install -y ffmpeg gifsicle
else
    echo "❌ No supported package manager found"
    echo "Please install ffmpeg and gifsicle manually"
    exit 1
fi

echo "✅ Installation complete!"
echo "🚀 You can now run the Python Video Converter"
'''
        
        else:  # Windows
            return '''@echo off
REM FFmpeg and Gifsicle installer for Windows

echo 🪟 Installing dependencies on Windows...
echo.

REM Check for package managers and try to install
echo 📦 Checking for package managers...

REM Try Chocolatey
choco --version >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ Chocolatey found, installing FFmpeg...
    choco install ffmpeg -y
    choco install gifsicle -y
    goto :success
)

REM Try Scoop
scoop --version >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ Scoop found, installing FFmpeg...
    scoop install ffmpeg
    scoop install gifsicle
    goto :success
)

REM Try winget
winget --version >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ winget found, installing FFmpeg...
    winget install Gyan.FFmpeg --accept-package-agreements --accept-source-agreements
    goto :success
)

echo ❌ No package manager found. Manual installation required:
echo.
echo 💡 Install a package manager first:
echo    Chocolatey: https://chocolatey.org/install
echo    Scoop: https://scoop.sh/
echo    winget: Built into Windows 10 1809+
echo.
echo 🔧 Or install manually:
echo    1. Download FFmpeg: https://www.gyan.dev/ffmpeg/builds/
echo    2. Extract to C:\ffmpeg
echo    3. Add C:\ffmpeg\bin to PATH
echo.
echo    For Gifsicle (optional):
echo    1. Download: https://www.lcdf.org/gifsicle/
echo    2. Extract and add to PATH
echo.
echo Press any key to open FFmpeg download page...
pause
start https://www.gyan.dev/ffmpeg/builds/
goto :end

:success
echo.
echo ✅ Installation complete!
echo 🚀 You can now run the Python Video Converter
echo    python src/gui_launcher.py
echo.

:end
pause
'''

def check_system_dependencies(auto_install: bool = False) -> bool:
    """Check system dependencies and optionally install."""
    checker = SystemChecker()
    results = checker.check_all_dependencies(auto_install)
    
    # FFmpeg is required, Gifsicle is optional
    ffmpeg_available = results.get('ffmpeg', False)
    
    if not ffmpeg_available and not auto_install:
        print("\n🛠️  To auto-install dependencies, run:")
        print("   python -c \"from src.utils.system_check import check_system_dependencies; check_system_dependencies(auto_install=True)\"")
        
        # Create installer script
        installer_script = checker.create_dependency_installer_script()
        print(f"\n📜 Or run the generated script: ./{installer_script}")
    
    return ffmpeg_available

def main():
    """Main function for standalone execution."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Check and install system dependencies')
    parser.add_argument('--install', action='store_true', help='Automatically install missing dependencies')
    args = parser.parse_args()
    
    check_system_dependencies(auto_install=args.install)

if __name__ == '__main__':
    main()
