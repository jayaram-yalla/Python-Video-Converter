#!/usr/bin/env python3
"""Test script to verify Python Video Converter installation."""

import os
import sys
from pathlib import Path


def test_imports():
    """Test that all modules can be imported successfully."""
    print("🧪 Testing imports...")
    
    try:
        from src.video_converter import VideoConverter
        from src.video_types import Format, ConversionOptions
        from src.utils.ffmpeg_utils import get_cpu_count, make_even
        print("✅ Core modules imported successfully")
    except ImportError as e:
        print(f"❌ Core import failed: {e}")
        return False
    
    try:
        from src.cli import main as cli_main
        print("✅ CLI module imported successfully")
    except ImportError as e:
        print(f"❌ CLI import failed: {e}")
        return False
    
    try:
        from src.gui.main_window import VideoConverterGUI
        print("✅ GUI module imported successfully")
    except ImportError as e:
        print(f"⚠️  GUI import failed: {e}")
        print("   This is optional - GUI dependencies may not be installed")
    
    return True


def test_ffmpeg():
    """Test FFmpeg availability."""
    print("\n🎬 Testing FFmpeg...")
    
    import subprocess
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'], 
            capture_output=True, 
            text=True, 
            timeout=5
        )
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ FFmpeg available: {version_line}")
            return True
        else:
            print(f"❌ FFmpeg command failed with return code {result.returncode}")
            return False
    except FileNotFoundError:
        print("❌ FFmpeg not found in PATH")
        print("   Install with: brew install ffmpeg (macOS) or apt install ffmpeg (Ubuntu)")
        return False
    except subprocess.TimeoutExpired:
        print("❌ FFmpeg command timed out")
        return False


def test_converter():
    """Test basic converter functionality."""
    print("\n🔧 Testing converter functionality...")
    
    try:
        from src.video_converter import VideoConverter
        from src.video_types import Format
        
        converter = VideoConverter()
        
        # Test format support
        formats = converter.get_supported_formats()
        print(f"✅ Supports {len(formats)} formats: {[f.value for f in formats]}")
        
        # Test format extensions
        for fmt in formats:
            ext = converter.get_output_extension(fmt)
            print(f"   {fmt.value.upper()}: .{ext}")
        
        print("✅ Converter functionality working")
        return True
        
    except Exception as e:
        print(f"❌ Converter test failed: {e}")
        return False


def test_utils():
    """Test utility functions."""
    print("\n🛠️  Testing utilities...")
    
    try:
        from src.utils.ffmpeg_utils import make_even, are_dimensions_even, get_cpu_count
        
        # Test make_even function
        assert make_even(123) == 124
        assert make_even(124) == 124
        print("✅ make_even function working")
        
        # Test dimensions check
        assert are_dimensions_even(640, 480) == True
        assert are_dimensions_even(641, 480) == False
        print("✅ dimension checking working")
        
        # Test CPU count
        cpu_count = get_cpu_count()
        print(f"✅ CPU count: {cpu_count} cores available for processing")
        
        return True
        
    except Exception as e:
        print(f"❌ Utils test failed: {e}")
        return False


def test_gui_import():
    """Test GUI module (optional)."""
    print("\n🖥️  Testing GUI (optional)...")
    
    try:
        from src.gui.main_window import VideoConverterGUI
        print("✅ GUI classes available")
        
        # Test CustomTkinter availability
        try:
            import customtkinter
            print("✅ CustomTkinter available for modern GUI")
        except ImportError:
            print("⚠️  CustomTkinter not available, will use standard tkinter")
        
        return True
        
    except ImportError as e:
        print(f"⚠️  GUI not available: {e}")
        print("   Install GUI dependencies with: pip install -r requirements-gui.txt")
        return False


def show_usage_examples():
    """Show usage examples."""
    print("\n📖 Usage Examples:")
    print("=" * 50)
    
    print("\n🖥️  GUI Usage:")
    print("   python src/gui_launcher.py")
    print("   python examples/gui_example.py")
    
    print("\n💻 CLI Usage:")
    print("   python -m src.cli formats")
    print("   python -m src.cli info video.mp4")
    print("   python -m src.cli convert video.mp4 output.gif --format gif --fps 15")
    print("   python -m src.cli gif video.mp4 --width 480")
    print("   python -m src.cli mp4 video.mov --fps 30")
    
    print("\n🐍 Python API Usage:")
    print("""   from src.video_converter import VideoConverter
   from src.video_types import Format
   
   converter = VideoConverter()
   converter.quick_convert_to_gif('input.mp4', fps=15, width=480)
   converter.quick_convert_to_mp4('input.mov', fps=30)""")


def main():
    """Run all tests."""
    print("🚀 Python Video Converter - Installation Test")
    print("=" * 60)
    
    # Run tests
    tests = [
        test_imports,
        test_ffmpeg,
        test_converter,
        test_utils,
        test_gui_import
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
    
    # Show results
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Installation is successful.")
    elif passed >= total - 1:  # Allow GUI test to fail
        print("✅ Core installation successful! (GUI optional)")
    else:
        print("⚠️  Some tests failed. Check the output above.")
        return False
    
    # Show usage examples
    show_usage_examples()
    
    print(f"\n🎬 Ready to convert videos!")
    print(f"📁 Working directory: {os.getcwd()}")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
