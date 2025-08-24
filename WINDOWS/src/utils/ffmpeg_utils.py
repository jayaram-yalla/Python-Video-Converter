"""FFmpeg utility functions."""

import re
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from typing import List, Optional, Dict, Any, Callable

import ffmpeg
import psutil

from ..video_types import ConversionOptions, VideoInfo, ProgressInfo


def make_even(number: int) -> int:
    """Make a number even by rounding to nearest even number."""
    return 2 * round(number / 2)


def are_dimensions_even(width: int, height: int) -> bool:
    """Check if both width and height are even numbers."""
    return width % 2 == 0 and height % 2 == 0


def get_video_info(file_path: str) -> VideoInfo:
    """Get information about a video file using ffprobe."""
    try:
        probe = ffmpeg.probe(file_path)
        
        video_stream = next(
            (stream for stream in probe['streams'] if stream['codec_type'] == 'video'),
            None
        )
        
        if not video_stream:
            raise ValueError(f"No video stream found in {file_path}")
        
        # Extract video information
        width = int(video_stream['width'])
        height = int(video_stream['height'])
        duration = float(probe['format']['duration'])
        
        # Calculate FPS
        fps_str = video_stream.get('avg_frame_rate', '30/1')
        fps_parts = fps_str.split('/')
        fps = float(fps_parts[0]) / float(fps_parts[1]) if len(fps_parts) == 2 else 30.0
        
        # Check for audio streams
        has_audio = any(
            stream['codec_type'] == 'audio' for stream in probe['streams']
        )
        
        # Get encoding
        encoding = video_stream.get('codec_name')
        
        return VideoInfo(
            width=width,
            height=height,
            duration=duration,
            fps=fps,
            encoding=encoding,
            has_audio=has_audio
        )
        
    except Exception as e:
        raise ValueError(f"Failed to get video info for {file_path}: {e}")


def extract_progress_from_line(
    line: str, 
    conversion_start_time: float, 
    duration_ms: float
) -> Optional[ProgressInfo]:
    """Extract progress information from FFmpeg stderr output."""
    
    # Extract speed (e.g., "speed=2.5x")
    speed_match = re.search(r'speed=\s*(-?\d+(?:\.\d+)?)', line)
    speed = float(speed_match.group(1)) if speed_match else 0.0
    
    # Extract time processed (e.g., "time=00:01:23.45")
    time_match = re.search(r'time=\s*(\d{2}):(\d{2}):(\d{2})\.(\d{2})', line)
    
    if time_match and speed > 0:
        hours, minutes, seconds, centiseconds = map(int, time_match.groups())
        processed_ms = (hours * 3600 + minutes * 60 + seconds) * 1000 + centiseconds * 10
        
        progress = min(processed_ms / duration_ms, 1.0) if duration_ms > 0 else 0.0
        
        # Wait for speed to stabilize
        conversion_duration = time.time() - conversion_start_time
        if processed_ms > 2000 or conversion_duration > 15:  # 2 seconds or 15 seconds real time
            ms_remaining = (duration_ms - processed_ms) / speed if speed > 0 else 0
            estimate = format_time_estimate(max(ms_remaining / 1000, 1))
            return ProgressInfo(progress=progress, action="Converting", estimate=estimate)
        
        return ProgressInfo(progress=progress, action="Converting")
    
    return None


def format_time_estimate(seconds: float) -> str:
    """Format time estimate in a human-readable format."""
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes}m"
    else:
        hours = int(seconds / 3600)
        minutes = int((seconds % 3600) / 60)
        return f"{hours}h {minutes}m"


def build_ffmpeg_args(
    input_path: str,
    output_path: str,
    options: ConversionOptions,
    format_specific_args: List[str]
) -> List[str]:
    """Build FFmpeg arguments with common options and format-specific args."""
    args = ['-i', input_path]
    
    # Add timing options if cropping
    if options.should_crop and options.start_time > 0:
        args.extend(['-ss', str(options.start_time)])
    
    if options.should_crop and options.end_time:
        args.extend(['-to', str(options.end_time)])
    
    # Add dimension options if cropping or dimensions not even
    if options.width and options.height:
        if options.should_crop or not are_dimensions_even(options.width, options.height):
            even_width = make_even(options.width)
            even_height = make_even(options.height)
            args.extend(['-s', f'{even_width}x{even_height}'])
    
    # Add mute option
    if options.should_mute:
        args.append('-an')
    
    # Add format-specific arguments
    args.extend(format_specific_args)
    
    # Add output path
    args.append(output_path)
    
    return args


def run_ffmpeg_with_progress(
    args: List[str],
    options: ConversionOptions,
    action: str = "Converting"
) -> str:
    """Run FFmpeg command with progress tracking."""
    
    # Get video duration for progress calculation
    video_info = get_video_info(options.input_path)
    duration = options.end_time - options.start_time if options.end_time else video_info.duration
    duration_ms = duration * 1000
    
    conversion_start_time = time.time()
    
    # Build the command
    cmd = ['ffmpeg', '-y'] + args  # -y to overwrite output files
    
    # Run the process
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        bufsize=1
    )
    
    # Progress tracking with proper stderr handling
    stderr_lines = []
    
    try:
        # Read stderr line by line for progress tracking
        while True:
            if process.poll() is not None:
                # Process has finished, read any remaining output
                remaining_output = process.stderr.read()
                if remaining_output:
                    stderr_lines.append(remaining_output)
                break
                
            line = process.stderr.readline()
            if line:
                stderr_lines.append(line)
                if line.strip():
                    progress_info = extract_progress_from_line(
                        line, conversion_start_time, duration_ms
                    )
                    if progress_info and options.on_progress:
                        options.on_progress(
                            action, 
                            progress_info.progress, 
                            progress_info.estimate
                        )
        
        # Get stdout
        stdout, _ = process.communicate()
        stderr = ''.join(stderr_lines)
        
        if process.returncode != 0:
            raise subprocess.CalledProcessError(
                process.returncode, cmd, output=stdout, stderr=stderr
            )
        
        return options.output_path
        
    except Exception as e:
        # Terminate the process if still running
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
        raise e


def create_temp_file(suffix: str = '.mp4') -> str:
    """Create a temporary file and return its path."""
    import platform
    import os
    
    # On Windows, use a more reliable temp directory
    if platform.system() == "Windows":
        temp_dir = os.environ.get('TEMP', tempfile.gettempdir())
        # Ensure the temp directory exists
        os.makedirs(temp_dir, exist_ok=True)
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix, dir=temp_dir)
    else:
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    
    temp_file.close()
    return temp_file.name


def get_cpu_count() -> int:
    """Get the number of available CPU cores, leaving one free."""
    return max(psutil.cpu_count() - 1, 1)
