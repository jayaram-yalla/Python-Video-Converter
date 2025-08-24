#!/usr/bin/env python3
"""Windows-specific test script for Python Video Converter."""

import os
import sys
import platform
import subprocess
import tempfile
from pathlib import Path


def test_windows_compatibility():
    """Test Windows-specific features and compatibility."""
    print("🪟 Testing Windows Compatibility")
    print("=" * 40)
    
    # Test 1: Platform detection
    print("\n1. Platform Detection:")
    print(f"   System: {platform.system()}")
    print(f"   Release: {platform.release()}")
    print(f"   Version: {platform.version()}")
    print(f"   Architecture: {platform.architecture()}")
    print(f"   Machine: {platform.machine()}")
    
    is_windows = platform.system() == "Windows"
    print(f"   Is Windows: {'✅ Yes' if is_windows else '❌ No'}")
    
    # Test 2: Python environment
    print("\n2. Python Environment:")
    print(f"   Python version: {sys.version}")
    print(f"   Executable: {sys.executable}")
    
    # Check if in virtual environment
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    print(f"   Virtual environment: {'✅ Yes' if in_venv else '❌ No'}")
    
    # Test 3: Package imports
    print("\n3. Package Imports:")
    required_packages = [
        'ffmpeg',
        'tqdm', 
        'click',
        'PIL',
        'psutil'
    ]
    
    optional_packages = [
        'customtkinter',
        'darkdetect',
        'winreg' if is_windows else None
    ]
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"   {package}: ✅ Available")
        except ImportError:
            print(f"   {package}: ❌ Missing")
    
    for package in optional_packages:
        if package is None:
            continue
        try:
            __import__(package)
            print(f"   {package}: ✅ Available (optional)")
        except ImportError:
            print(f"   {package}: ⚠️  Missing (optional)")
    
    # Test 4: System dependencies
    print("\n4. System Dependencies:")
    
    # Test FFmpeg
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'], 
            capture_output=True, 
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"   FFmpeg: ✅ {version_line}")
        else:
            print(f"   FFmpeg: ❌ Error")
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print(f"   FFmpeg: ❌ Not found")
    
    # Test Gifsicle (optional)
    try:
        result = subprocess.run(
            ['gifsicle', '--version'], 
            capture_output=True, 
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print(f"   Gifsicle: ✅ {result.stdout.strip().split()[0]}")
        else:
            print(f"   Gifsicle: ⚠️  Error (optional)")
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print(f"   Gifsicle: ⚠️  Not found (optional)")
    
    # Test 5: Windows-specific features
    if is_windows:
        print("\n5. Windows-Specific Features:")
        
        # Test Windows registry access
        try:
            import winreg
            print("   Registry access: ✅ Available")
            
            # Test PATH access
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment', 0, winreg.KEY_READ) as key:
                    path, _ = winreg.QueryValueEx(key, 'PATH')
                    print(f"   PATH access: ✅ Available ({len(path)} chars)")
            except:
                print("   PATH access: ⚠️  Limited")
                
        except ImportError:
            print("   Registry access: ❌ Not available")
        
        # Test high DPI awareness
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
            print("   High DPI support: ✅ Available")
        except:
            print("   High DPI support: ⚠️  Limited")
        
        # Test temp directory
        temp_dirs = [
            os.environ.get('TEMP'),
            os.environ.get('TMP'), 
            tempfile.gettempdir()
        ]
        
        print("   Temp directories:")
        for i, temp_dir in enumerate(temp_dirs):
            if temp_dir and os.path.exists(temp_dir):
                print(f"     {['TEMP', 'TMP', 'Default'][i]}: ✅ {temp_dir}")
            else:
                print(f"     {['TEMP', 'TMP', 'Default'][i]}: ❌ Not available")
        
        # Test package managers
        print("   Package managers:")
        managers = ['choco', 'scoop', 'winget']
        for manager in managers:
            try:
                result = subprocess.run(
                    [manager, '--version'], 
                    capture_output=True, 
                    timeout=3
                )
                if result.returncode == 0:
                    print(f"     {manager}: ✅ Available")
                else:
                    print(f"     {manager}: ❌ Not working")
            except:
                print(f"     {manager}: ❌ Not found")
    
    # Test 6: Core functionality
    print("\n6. Core Functionality:")
    
    try:
        from src.video_converter import VideoConverter
        converter = VideoConverter()
        formats = converter.get_supported_formats()
        print(f"   VideoConverter: ✅ {len(formats)} formats supported")
    except Exception as e:
        print(f"   VideoConverter: ❌ Error: {e}")
    
    try:
        from src.utils.system_check import SystemChecker
        checker = SystemChecker()
        print(f"   SystemChecker: ✅ Available")
    except Exception as e:
        print(f"   SystemChecker: ❌ Error: {e}")
    
    # Test 7: GUI components
    print("\n7. GUI Components:")
    
    try:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()  # Hide the window
        root.destroy()
        print("   tkinter: ✅ Available")
    except Exception as e:
        print(f"   tkinter: ❌ Error: {e}")
    
    try:
        import customtkinter as ctk
        print("   CustomTkinter: ✅ Available")
    except ImportError:
        print("   CustomTkinter: ⚠️  Not available (using standard tkinter)")
    
    try:
        from src.gui.main_window import VideoConverterGUI
        print("   GUI Interface: ✅ Available")
    except Exception as e:
        print(f"   GUI Interface: ❌ Error: {e}")
    
    # Test 8: File operations
    print("\n8. File Operations:")
    
    try:
        # Test temp file creation
        from src.utils.ffmpeg_utils import create_temp_file
        temp_path = create_temp_file('.test')
        
        if os.path.exists(temp_path):
            os.remove(temp_path)
            print("   Temp file creation: ✅ Working")
        else:
            print("   Temp file creation: ❌ Failed")
    except Exception as e:
        print(f"   Temp file creation: ❌ Error: {e}")
    
    # Test file permissions
    try:
        test_dir = Path.cwd() / 'test_permissions'
        test_dir.mkdir(exist_ok=True)
        test_file = test_dir / 'test.txt'
        test_file.write_text('test')
        test_file.unlink()
        test_dir.rmdir()
        print("   File permissions: ✅ Working")
    except Exception as e:
        print(f"   File permissions: ❌ Error: {e}")
    
    print("\n" + "=" * 40)
    print("✅ Windows compatibility test complete!")
    print("\n💡 If you see any ❌ errors above:")
    print("   - Run setup_windows.bat to fix missing dependencies")
    print("   - Check README_WINDOWS.md for troubleshooting")
    print("\n🚀 Ready to use Python Video Converter on Windows!")


def test_cli():
    """Test CLI functionality."""
    print("\n🔧 Testing CLI...")
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'src.cli', 'formats', '--skip-deps-check'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("   CLI formats command: ✅ Working")
        else:
            print(f"   CLI formats command: ❌ Error: {result.stderr}")
    except Exception as e:
        print(f"   CLI test: ❌ Error: {e}")


def main():
    """Main test function."""
    test_windows_compatibility()
    test_cli()


if __name__ == "__main__":
    main()
