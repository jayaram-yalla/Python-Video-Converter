#!/usr/bin/env python3
"""Test GUI conversion functionality."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.video_converter import VideoConverter
from src.video_types import Format

def progress_callback(action: str, progress: float, estimate: str = None):
    """Test progress callback."""
    print(f"Progress: {action} - {progress*100:.1f}%", end="")
    if estimate:
        print(f" (ETA: {estimate})")
    else:
        print()

def main():
    """Test conversion with progress."""
    input_file = "/Users/jayaramyalla/Documents/cursor/Kap/test/fixtures/input.mp4"
    output_file = "test_gui_output.gif"
    
    if not os.path.exists(input_file):
        print(f"❌ Input file not found: {input_file}")
        return
    
    print("🎬 Testing GUI-style conversion...")
    print(f"📥 Input: {input_file}")
    print(f"📤 Output: {output_file}")
    
    converter = VideoConverter()
    
    try:
        result = converter.convert_with_progress(
            input_path=input_file,
            output_path=output_file,
            format_type=Format.GIF,
            fps=10,
            width=320,
            height=240,
            progress_callback=progress_callback
        )
        
        if os.path.exists(result):
            size_mb = os.path.getsize(result) / (1024 * 1024)
            print(f"✅ Conversion successful!")
            print(f"📁 Output: {result}")
            print(f"📊 Size: {size_mb:.2f} MB")
        else:
            print("❌ Output file not created")
            
    except Exception as e:
        print(f"❌ Conversion failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
