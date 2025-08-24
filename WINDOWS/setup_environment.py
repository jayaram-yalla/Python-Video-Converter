#!/usr/bin/env python3
"""Complete environment setup for Python Video Converter."""

import os
import sys
import subprocess
import platform
from pathlib import Path


def main():
    """Main setup function."""
    print("🚀 Python Video Converter - Complete Setup")
    print("=" * 50)
    
    # Step 1: Check Python version
    check_python_version()
    
    # Step 2: Check virtual environment
    check_virtual_environment()
    
    # Step 3: Install Python dependencies
    install_python_dependencies()
    
    # Step 4: Check system dependencies
    check_system_dependencies()
    
    # Step 5: Run tests
    run_tests()
    
    # Step 6: Show completion
    show_completion_message()


def check_python_version():
    """Check Python version compatibility."""
    print("\n🐍 Checking Python version...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} is not supported")
        print("   Requires Python 3.8 or higher")
        sys.exit(1)
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")


def check_virtual_environment():
    """Check if we're in a virtual environment."""
    print("\n📦 Checking virtual environment...")
    
    # Check if we're in a venv
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    
    if in_venv:
        print("✅ Running in virtual environment")
    else:
        print("⚠️  Not in virtual environment")
        
        # Check if venv exists
        venv_path = Path("venv")
        if venv_path.exists():
            print("💡 Virtual environment found but not activated")
            print("   Please run: source venv/bin/activate")
        else:
            print("💡 No virtual environment found")
            print("   Creating virtual environment...")
            
            try:
                subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
                print("✅ Virtual environment created")
                print("   Please run: source venv/bin/activate")
                print("   Then run this setup script again")
            except subprocess.CalledProcessError as e:
                print(f"❌ Failed to create virtual environment: {e}")
                sys.exit(1)
        
        sys.exit(0)


def install_python_dependencies():
    """Install Python dependencies."""
    print("\n📚 Installing Python dependencies...")
    
    # Core dependencies
    if Path("requirements.txt").exists():
        print("📦 Installing core dependencies...")
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
            ], check=True)
            print("✅ Core dependencies installed")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install core dependencies: {e}")
            sys.exit(1)
    
    # GUI dependencies
    if Path("requirements-gui.txt").exists():
        print("🖥️  Installing GUI dependencies...")
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", "requirements-gui.txt"
            ], check=True)
            print("✅ GUI dependencies installed")
        except subprocess.CalledProcessError as e:
            print(f"⚠️  GUI dependencies failed: {e}")
            print("   GUI may not work, but CLI will be available")
    
    # Install package in editable mode
    print("🔧 Installing package in editable mode...")
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-e", "."
        ], check=True)
        print("✅ Package installed in editable mode")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install package: {e}")
        sys.exit(1)


def check_system_dependencies():
    """Check and optionally install system dependencies."""
    print("\n🔧 Checking system dependencies...")
    
    try:
        from src.utils.system_check import check_system_dependencies
        
        dependencies_ok = check_system_dependencies(auto_install=False)
        
        if not dependencies_ok:
            print("\n❌ Some system dependencies are missing!")
            
            choice = input("""
Choose an option:
1. Try to auto-install dependencies
2. Create installation script
3. Skip (install manually later)

Enter choice (1-3): """).strip()
            
            if choice == "1":
                print("📦 Attempting to install dependencies...")
                check_system_dependencies(auto_install=True)
                
            elif choice == "2":
                from src.utils.system_check import SystemChecker
                checker = SystemChecker()
                script_path = checker.create_dependency_installer_script()
                print(f"📜 Created installer script: {script_path}")
                print(f"   Run: ./{script_path}")
                
            else:
                print("⚠️  Skipping system dependency installation")
                print("   Install FFmpeg manually before using the converter")
        else:
            print("✅ All system dependencies available!")
            
    except ImportError:
        print("⚠️  Cannot check system dependencies (package not installed)")


def run_tests():
    """Run installation tests."""
    print("\n🧪 Running installation tests...")
    
    try:
        # Test imports
        print("   Testing imports...")
        from src.video_converter import VideoConverter
        from src.video_types import Format
        
        # Test converter
        print("   Testing converter...")
        converter = VideoConverter()
        formats = converter.get_supported_formats()
        print(f"   Supports {len(formats)} formats: {[f.value for f in formats]}")
        
        # Test CLI
        print("   Testing CLI...")
        result = subprocess.run([
            sys.executable, "-m", "src.cli", "formats", "--skip-deps-check"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ All tests passed!")
        else:
            print(f"⚠️  CLI test failed: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Tests failed: {e}")


def show_completion_message():
    """Show completion message with usage instructions."""
    print("\n🎉 Setup Complete!")
    print("=" * 50)
    
    print("\n🚀 Ready to convert videos!")
    print("\n📖 Usage Examples:")
    
    print("\n🖥️  GUI Interface:")
    print("   python src/gui_launcher.py")
    print("   python demo_gui_features.py")
    
    print("\n💻 Command Line:")
    print("   python -m src.cli formats")
    print("   python -m src.cli deps --install")
    print("   python -m src.cli info video.mp4")
    print("   python -m src.cli gif video.mp4 --fps 15 --width 480")
    
    print("\n🐍 Python API:")
    print("   python examples/basic_usage.py")
    print("   python test_installation.py")
    
    print("\n🔧 Dependency Management:")
    print("   python -m src.cli deps                    # Check dependencies")
    print("   python -m src.cli deps --install          # Auto-install")
    print("   python -m src.cli deps --create-script    # Create installer script")
    
    print("\n📁 Project Structure:")
    print("   src/                 - Core source code")
    print("   src/gui/             - GUI interface")
    print("   src/converters/      - Format converters")
    print("   examples/            - Usage examples")
    print("   venv/                - Virtual environment")
    
    print(f"\n📍 Working Directory: {os.getcwd()}")
    print("\n🎬 Happy converting! 🎬")


if __name__ == "__main__":
    main()
