#!/usr/bin/env python3
"""Demo script showcasing the enhanced GUI features."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

def demo_gui_features():
    """Launch GUI and demonstrate new features."""
    try:
        from src.gui.main_window import VideoConverterGUI
        
        print("🚀 Launching Enhanced Python Video Converter GUI...")
        print("\n✨ New Features Added:")
        print("📐 Width & Height: Now editable dropdowns with common resolutions")
        print("🎞️  FPS: Editable dropdown with standard frame rates")
        print("🎯 Quick Presets: 480p, 720p, 1080p, 4K, Square, Portrait")
        print("📹 Auto-Detect: Automatically detect input video resolution")
        print("🗑️  Clear: Reset resolution fields")
        
        print("\n🔧 Available Options:")
        print("   • Width dropdown: 320, 480, 640, 720, 854, 1280, 1920, 2560, 3840")
        print("   • Height dropdown: 240, 320, 360, 480, 576, 720, 1080, 1440, 2160")
        print("   • FPS dropdown: 10, 12, 15, 20, 24, 25, 30, 48, 50, 60, 120")
        print("   • All fields are editable - type custom values if needed!")
        
        print("\n🎮 How to Use:")
        print("   1. Select input video file")
        print("   2. Choose output format (GIF, MP4, WebM, APNG, HEVC, AV1)")
        print("   3. Click preset buttons (480p, 720p, etc.) OR")
        print("   4. Use dropdowns to select width/height/fps OR")
        print("   5. Type custom values directly OR")
        print("   6. Click 'Auto-Detect' to use input video resolution")
        print("   7. Click 'Convert Video' to start!")
        
        print("\n🖥️  Starting GUI...")
        
        # Create and launch GUI
        app = VideoConverterGUI()
        
        # Set some sensible defaults
        app.format_var.set("gif")
        app.fps_var.set("20")
        
        app.run()
        
    except ImportError as e:
        print(f"❌ GUI dependencies not available: {e}")
        print("Install with: pip install customtkinter")
        return False
    
    return True


if __name__ == "__main__":
    demo_gui_features()
