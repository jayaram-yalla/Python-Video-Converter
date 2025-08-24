"""Basic usage examples for Python Video Converter."""

import os
from pathlib import Path

from src.video_converter import VideoConverter
from src.video_types import Format


def progress_callback(action: str, progress: float, estimate: str = None):
    """Progress callback that prints conversion progress."""
    percentage = progress * 100
    print(f"\r{action}: {percentage:.1f}%", end="")
    if estimate:
        print(f" (ETA: {estimate})", end="")
    if progress >= 1.0:
        print(" ✅")
    else:
        print("", end="", flush=True)


def convert_to_gif_example():
    """Example: Convert video to high-quality GIF."""
    print("🎬 Converting to GIF...")
    
    converter = VideoConverter()
    
    # Replace with your actual input file
    input_file = "sample_video.mp4"
    if not os.path.exists(input_file):
        print(f"⚠️  Sample file {input_file} not found. Please provide a valid video file.")
        return
    
    try:
        output_path = converter.quick_convert_to_gif(
            input_path=input_file,
            fps=20,
            width=480,
            should_loop=True,
            progress_callback=progress_callback
        )
        print(f"✅ GIF created: {output_path}")
        
        # Show file size
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"📁 File size: {size_mb:.2f} MB")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def convert_to_mp4_example():
    """Example: Convert video to optimized MP4."""
    print("\n🎬 Converting to MP4...")
    
    converter = VideoConverter()
    
    input_file = "sample_video.mov"
    if not os.path.exists(input_file):
        print(f"⚠️  Sample file {input_file} not found. Please provide a valid video file.")
        return
    
    try:
        output_path = converter.quick_convert_to_mp4(
            input_path=input_file,
            fps=30,
            width=1280,
            height=720,
            should_mute=False,
            progress_callback=progress_callback
        )
        print(f"✅ MP4 created: {output_path}")
        
        # Show file size
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"📁 File size: {size_mb:.2f} MB")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def convert_with_trimming_example():
    """Example: Convert a specific portion of a video."""
    print("\n🎬 Converting with trimming...")
    
    converter = VideoConverter()
    
    input_file = "long_video.mp4"
    if not os.path.exists(input_file):
        print(f"⚠️  Sample file {input_file} not found. Please provide a valid video file.")
        return
    
    try:
        output_path = converter.convert_with_progress(
            input_path=input_file,
            output_path="trimmed_clip.gif",
            format_type=Format.GIF,
            start_time=10.0,  # Start at 10 seconds
            end_time=20.0,   # End at 20 seconds
            fps=15,
            width=600,
            should_crop=True,
            should_loop=True,
            progress_callback=progress_callback
        )
        print(f"✅ Trimmed GIF created: {output_path}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def convert_multiple_formats_example():
    """Example: Convert one video to multiple formats."""
    print("\n🎬 Converting to multiple formats...")
    
    converter = VideoConverter()
    
    input_file = "sample_video.mp4"
    if not os.path.exists(input_file):
        print(f"⚠️  Sample file {input_file} not found. Please provide a valid video file.")
        return
    
    formats_to_convert = [
        (Format.GIF, "demo.gif"),
        (Format.MP4, "demo_h264.mp4"),
        (Format.WEBM, "demo.webm"),
        (Format.HEVC, "demo_hevc.mp4"),
    ]
    
    for format_type, output_name in formats_to_convert:
        print(f"\n📹 Converting to {format_type.value.upper()}...")
        
        try:
            output_path = converter.convert_with_progress(
                input_path=input_file,
                output_path=output_name,
                format_type=format_type,
                fps=30 if format_type != Format.GIF else 15,
                width=640,
                height=360,
                should_crop=True,
                progress_callback=progress_callback
            )
            
            # Show file size
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f"✅ {format_type.value.upper()} created: {output_path} ({size_mb:.2f} MB)")
            
        except Exception as e:
            print(f"❌ Error converting to {format_type.value}: {e}")


def batch_convert_example():
    """Example: Batch convert multiple files."""
    print("\n🎬 Batch converting files...")
    
    converter = VideoConverter()
    
    # Find all video files in current directory
    video_extensions = ['.mp4', '.mov', '.avi', '.mkv', '.webm']
    video_files = []
    
    for ext in video_extensions:
        video_files.extend(Path('.').glob(f'*{ext}'))
    
    if not video_files:
        print("⚠️  No video files found in current directory.")
        return
    
    print(f"Found {len(video_files)} video file(s)")
    
    for video_file in video_files:
        print(f"\n📹 Processing: {video_file.name}")
        
        try:
            output_path = converter.quick_convert_to_gif(
                input_path=str(video_file),
                fps=15,
                width=400,
                progress_callback=progress_callback
            )
            
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f"✅ GIF created: {output_path} ({size_mb:.2f} MB)")
            
        except Exception as e:
            print(f"❌ Error processing {video_file.name}: {e}")


def main():
    """Run all examples."""
    print("🚀 Python Video Converter Examples")
    print("=" * 40)
    
    # Show supported formats
    converter = VideoConverter()
    formats = [f.value for f in converter.get_supported_formats()]
    print(f"📋 Supported formats: {', '.join(formats)}")
    
    # Run examples
    convert_to_gif_example()
    convert_to_mp4_example()
    convert_with_trimming_example()
    convert_multiple_formats_example()
    batch_convert_example()
    
    print("\n🎉 Examples completed!")


if __name__ == "__main__":
    main()
