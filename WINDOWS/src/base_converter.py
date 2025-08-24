"""Base converter class for video format conversion."""

import os
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional, List

from .video_types import ConversionOptions, Format
from .utils.ffmpeg_utils import (
    get_video_info, 
    run_ffmpeg_with_progress,
    build_ffmpeg_args
)


class BaseConverter(ABC):
    """Abstract base class for video converters."""
    
    def __init__(self, format_type: Format):
        self.format_type = format_type
        self._check_ffmpeg_available()
    
    def _check_ffmpeg_available(self) -> None:
        """Check if FFmpeg is available in the system."""
        try:
            subprocess.run(
                ['ffmpeg', '-version'], 
                capture_output=True, 
                check=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError(
                "FFmpeg is not available. Please install FFmpeg and ensure it's in your PATH."
            )
    
    @abstractmethod
    def get_format_args(self, options: ConversionOptions) -> List[str]:
        """Get format-specific FFmpeg arguments."""
        pass
    
    @abstractmethod
    def get_file_extension(self) -> str:
        """Get the file extension for this format."""
        pass
    
    def validate_options(self, options: ConversionOptions) -> None:
        """Validate conversion options."""
        if not os.path.exists(options.input_path):
            raise FileNotFoundError(f"Input file not found: {options.input_path}")
        
        # Ensure output directory exists
        output_dir = os.path.dirname(options.output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        
        # Validate timing
        if options.end_time and options.start_time >= options.end_time:
            raise ValueError("Start time must be less than end time")
        
        # Get video info to validate against video duration
        video_info = get_video_info(options.input_path)
        
        if options.start_time >= video_info.duration:
            raise ValueError("Start time exceeds video duration")
        
        if options.end_time and options.end_time > video_info.duration:
            raise ValueError("End time exceeds video duration")
    
    def convert(self, options: ConversionOptions) -> str:
        """Convert video to the target format."""
        # Validate options
        self.validate_options(options)
        
        # Set default output path if not provided
        if not options.output_path:
            input_path = Path(options.input_path)
            output_name = f"{input_path.stem}_converted.{self.get_file_extension()}"
            options.output_path = str(input_path.parent / output_name)
        
        # Get format-specific arguments
        format_args = self.get_format_args(options)
        
        # Build complete FFmpeg arguments
        ffmpeg_args = build_ffmpeg_args(
            options.input_path,
            options.output_path,
            options,
            format_args
        )
        
        # Run conversion
        return run_ffmpeg_with_progress(ffmpeg_args, options)
    
    def get_output_path(self, input_path: str, output_dir: Optional[str] = None) -> str:
        """Generate output path for converted file."""
        input_path_obj = Path(input_path)
        
        if output_dir:
            output_dir_obj = Path(output_dir)
            output_dir_obj.mkdir(parents=True, exist_ok=True)
            return str(output_dir_obj / f"{input_path_obj.stem}.{self.get_file_extension()}")
        else:
            return str(input_path_obj.parent / f"{input_path_obj.stem}_converted.{self.get_file_extension()}")


class TwoPassConverter(BaseConverter):
    """Base class for converters that require two-pass conversion (like GIF with palette)."""
    
    @abstractmethod
    def get_first_pass_args(self, options: ConversionOptions) -> tuple[List[str], str]:
        """Get arguments for first pass and intermediate file path."""
        pass
    
    @abstractmethod
    def get_second_pass_args(self, options: ConversionOptions, intermediate_path: str) -> List[str]:
        """Get arguments for second pass using intermediate file."""
        pass
    
    def convert(self, options: ConversionOptions) -> str:
        """Convert video using two-pass process."""
        # Validate options
        self.validate_options(options)
        
        # Set default output path if not provided
        if not options.output_path:
            input_path = Path(options.input_path)
            output_name = f"{input_path.stem}_converted.{self.get_file_extension()}"
            options.output_path = str(input_path.parent / output_name)
        
        # First pass
        first_pass_args, intermediate_path = self.get_first_pass_args(options)
        first_pass_ffmpeg_args = build_ffmpeg_args(
            options.input_path,
            intermediate_path,
            options,
            first_pass_args
        )
        
        try:
            # Run first pass
            run_ffmpeg_with_progress(first_pass_ffmpeg_args, options, "Generating palette")
            
            # Check if intermediate file was created
            if not os.path.exists(intermediate_path):
                # Fallback if intermediate file wasn't created
                return self._fallback_convert(options)
            
            # Second pass
            second_pass_args = self.get_second_pass_args(options, intermediate_path)
            second_pass_ffmpeg_args = build_ffmpeg_args(
                options.input_path,
                options.output_path,
                options,
                second_pass_args
            )
            
            # Run second pass
            return run_ffmpeg_with_progress(second_pass_ffmpeg_args, options, "Converting")
            
        finally:
            # Clean up intermediate file
            if os.path.exists(intermediate_path):
                try:
                    os.remove(intermediate_path)
                except OSError:
                    pass  # Ignore cleanup errors
    
    def _fallback_convert(self, options: ConversionOptions) -> str:
        """Fallback conversion method when intermediate file creation fails."""
        # Default implementation uses single-pass conversion
        format_args = self.get_format_args(options)
        ffmpeg_args = build_ffmpeg_args(
            options.input_path,
            options.output_path,
            options,
            format_args
        )
        return run_ffmpeg_with_progress(ffmpeg_args, options)
