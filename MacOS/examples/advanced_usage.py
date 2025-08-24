"""Advanced usage examples for Python Video Converter."""

import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Tuple

from src.video_converter import VideoConverter
from src.video_types import Format, ConversionOptions
from src.utils.ffmpeg_utils import get_video_info


class AdvancedProgressTracker:
    """Advanced progress tracker with threading support."""
    
    def __init__(self, task_name: str):
        self.task_name = task_name
        self.start_time = time.time()
        self.last_update = 0
    
    def __call__(self, action: str, progress: float, estimate: str = None):
        """Thread-safe progress callback."""
        current_time = time.time()
        
        # Update only every 100ms to avoid spam
        if current_time - self.last_update < 0.1 and progress < 1.0:
            return
        
        self.last_update = current_time
        elapsed = current_time - self.start_time
        
        percentage = progress * 100
        print(f"[{self.task_name}] {action}: {percentage:.1f}% (Elapsed: {elapsed:.1f}s)", end="")
        
        if estimate:
            print(f" (ETA: {estimate})")
        elif progress >= 1.0:
            print(f" ✅ (Total: {elapsed:.1f}s)")
        else:
            print()


def analyze_video_example():
    """Example: Analyze video properties before conversion."""
    print("🔍 Analyzing video properties...")
    
    input_file = "sample_video.mp4"
    if not os.path.exists(input_file):
        print(f"⚠️  Sample file {input_file} not found.")
        return
    
    try:
        video_info = get_video_info(input_file)
        
        print(f"📹 Video Analysis for: {input_file}")
        print(f"   📐 Dimensions: {video_info.width}x{video_info.height}")
        print(f"   ⏱️  Duration: {video_info.duration:.2f} seconds")
        print(f"   🎞️  FPS: {video_info.fps:.2f}")
        print(f"   🎥 Encoding: {video_info.encoding}")
        print(f"   🔊 Has Audio: {video_info.has_audio}")
        
        # Calculate recommended settings
        is_landscape = video_info.width > video_info.height
        aspect_ratio = video_info.width / video_info.height
        
        print(f"\n💡 Recommendations:")
        
        # GIF recommendations
        if video_info.duration <= 30:
            gif_fps = min(20, int(video_info.fps))
            gif_width = 480 if is_landscape else int(480 / aspect_ratio)
            print(f"   GIF: {gif_fps} fps, {gif_width}px width (good for short clips)")
        else:
            print(f"   GIF: Consider trimming (duration: {video_info.duration:.1f}s)")
        
        # MP4 recommendations
        if video_info.width > 1920:
            print(f"   MP4: Consider scaling down from {video_info.width}px")
        else:
            print(f"   MP4: Current resolution suitable for MP4")
        
        # Format recommendations based on content
        if video_info.duration > 60:
            print(f"   Format: HEVC or AV1 for long videos (better compression)")
        else:
            print(f"   Format: MP4 or WebM for short videos")
            
    except Exception as e:
        print(f"❌ Error analyzing video: {e}")


def smart_gif_conversion():
    """Example: Smart GIF conversion with adaptive settings."""
    print("\n🧠 Smart GIF conversion...")
    
    input_file = "sample_video.mp4"
    if not os.path.exists(input_file):
        print(f"⚠️  Sample file {input_file} not found.")
        return
    
    try:
        # Analyze video first
        video_info = get_video_info(input_file)
        converter = VideoConverter()
        
        # Adaptive settings based on video properties
        if video_info.duration > 30:
            print("⚠️  Long video detected, using conservative settings")
            fps = 10
            max_width = 320
        elif video_info.duration > 10:
            print("📹 Medium length video, balanced settings")
            fps = 15
            max_width = 480
        else:
            print("⚡ Short video, high quality settings")
            fps = 20
            max_width = 640
        
        # Calculate optimal width maintaining aspect ratio
        aspect_ratio = video_info.width / video_info.height
        target_width = min(max_width, video_info.width)
        target_height = int(target_width / aspect_ratio)
        
        # Make dimensions even
        target_width = target_width - (target_width % 2)
        target_height = target_height - (target_height % 2)
        
        print(f"🎯 Target settings: {target_width}x{target_height} @ {fps}fps")
        
        tracker = AdvancedProgressTracker("Smart GIF")
        output_path = converter.convert_with_progress(
            input_path=input_file,
            output_path="smart_output.gif",
            format_type=Format.GIF,
            fps=fps,
            width=target_width,
            height=target_height,
            should_crop=True,
            should_loop=True,
            progress_callback=tracker
        )
        
        # Analyze output
        output_size_mb = os.path.getsize(output_path) / (1024 * 1024)
        compression_ratio = os.path.getsize(input_file) / os.path.getsize(output_path)
        
        print(f"📊 Results:")
        print(f"   📁 Output size: {output_size_mb:.2f} MB")
        print(f"   📉 Compression ratio: {compression_ratio:.1f}x")
        
    except Exception as e:
        print(f"❌ Error in smart conversion: {e}")


def parallel_conversion_example():
    """Example: Convert multiple files in parallel."""
    print("\n⚡ Parallel conversion example...")
    
    # Create sample task list
    tasks = [
        ("sample1.mp4", Format.GIF, "parallel_output1.gif"),
        ("sample2.mp4", Format.MP4, "parallel_output2.mp4"),
        ("sample3.mp4", Format.WEBM, "parallel_output3.webm"),
    ]
    
    # Filter tasks for existing files
    existing_tasks = []
    for input_file, format_type, output_file in tasks:
        if os.path.exists(input_file):
            existing_tasks.append((input_file, format_type, output_file))
        else:
            print(f"⚠️  Skipping {input_file} (not found)")
    
    if not existing_tasks:
        print("ℹ️  No input files found for parallel conversion demo")
        return
    
    def convert_task(task_info: Tuple[str, Format, str]) -> Tuple[str, bool, str]:
        """Convert a single video file."""
        input_file, format_type, output_file = task_info
        
        try:
            converter = VideoConverter()
            tracker = AdvancedProgressTracker(f"Task-{Path(input_file).stem}")
            
            converter.convert_with_progress(
                input_path=input_file,
                output_path=output_file,
                format_type=format_type,
                fps=20 if format_type == Format.GIF else 30,
                width=480,
                should_crop=True,
                progress_callback=tracker
            )
            
            return output_file, True, "Success"
            
        except Exception as e:
            return output_file, False, str(e)
    
    # Run conversions in parallel
    print(f"🚀 Starting {len(existing_tasks)} parallel conversions...")
    
    with ThreadPoolExecutor(max_workers=3) as executor:
        # Submit all tasks
        future_to_task = {
            executor.submit(convert_task, task): task 
            for task in existing_tasks
        }
        
        # Collect results
        for future in as_completed(future_to_task):
            task = future_to_task[future]
            output_file, success, message = future.result()
            
            if success:
                size_mb = os.path.getsize(output_file) / (1024 * 1024)
                print(f"✅ {output_file} completed ({size_mb:.2f} MB)")
            else:
                print(f"❌ {output_file} failed: {message}")


def custom_converter_example():
    """Example: Using custom conversion options."""
    print("\n🔧 Custom converter example...")
    
    input_file = "sample_video.mp4"
    if not os.path.exists(input_file):
        print(f"⚠️  Sample file {input_file} not found.")
        return
    
    converter = VideoConverter()
    
    # Custom options for different use cases
    conversion_scenarios = [
        {
            "name": "Social Media GIF",
            "format": Format.GIF,
            "output": "social_media.gif",
            "options": {
                "fps": 15,
                "width": 400,
                "should_loop": True,
                "lossy_compression": True
            }
        },
        {
            "name": "High Quality MP4",
            "format": Format.MP4,
            "output": "high_quality.mp4",
            "options": {
                "fps": 60,
                "width": 1920,
                "height": 1080,
                "should_mute": False
            }
        },
        {
            "name": "Web Optimized WebM",
            "format": Format.WEBM,
            "output": "web_optimized.webm",
            "options": {
                "fps": 30,
                "width": 1280,
                "height": 720,
                "should_mute": False
            }
        }
    ]
    
    for scenario in conversion_scenarios:
        print(f"\n📽️  Creating: {scenario['name']}")
        
        try:
            tracker = AdvancedProgressTracker(scenario['name'])
            
            output_path = converter.convert_with_progress(
                input_path=input_file,
                output_path=scenario['output'],
                format_type=scenario['format'],
                should_crop=True,
                progress_callback=tracker,
                **scenario['options']
            )
            
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f"   📁 Size: {size_mb:.2f} MB")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")


def compression_comparison():
    """Example: Compare different formats and their compression ratios."""
    print("\n📊 Compression comparison...")
    
    input_file = "sample_video.mp4"
    if not os.path.exists(input_file):
        print(f"⚠️  Sample file {input_file} not found.")
        return
    
    converter = VideoConverter()
    original_size = os.path.getsize(input_file)
    
    formats_to_test = [
        (Format.MP4, "H.264"),
        (Format.HEVC, "H.265/HEVC"),
        (Format.WEBM, "VP9"),
        (Format.AV1, "AV1"),
    ]
    
    results = []
    
    for format_type, description in formats_to_test:
        print(f"\n🧪 Testing {description}...")
        
        try:
            output_file = f"compression_test_{format_type.value}.mp4"
            tracker = AdvancedProgressTracker(description)
            
            converter.convert_with_progress(
                input_path=input_file,
                output_path=output_file,
                format_type=format_type,
                fps=30,
                width=1280,
                height=720,
                should_crop=True,
                progress_callback=tracker
            )
            
            output_size = os.path.getsize(output_file)
            compression_ratio = original_size / output_size
            size_mb = output_size / (1024 * 1024)
            
            results.append({
                'format': description,
                'size_mb': size_mb,
                'compression_ratio': compression_ratio,
                'file': output_file
            })
            
        except Exception as e:
            print(f"   ❌ {description} failed: {e}")
    
    # Display results
    if results:
        print(f"\n📈 Compression Results:")
        print(f"   Original: {original_size / (1024 * 1024):.2f} MB")
        print("-" * 50)
        
        # Sort by compression ratio
        results.sort(key=lambda x: x['compression_ratio'], reverse=True)
        
        for result in results:
            print(f"   {result['format']:12} {result['size_mb']:8.2f} MB "
                  f"({result['compression_ratio']:5.1f}x compression)")


def main():
    """Run all advanced examples."""
    print("🚀 Python Video Converter - Advanced Examples")
    print("=" * 50)
    
    # Run examples
    analyze_video_example()
    smart_gif_conversion()
    parallel_conversion_example()
    custom_converter_example()
    compression_comparison()
    
    print("\n🎉 Advanced examples completed!")


if __name__ == "__main__":
    main()
