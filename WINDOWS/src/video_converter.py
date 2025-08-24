"""Main video converter class that manages all format converters."""

from typing import Dict, Type, Optional, Callable

from .base_converter import BaseConverter
from .video_types import Format, ConversionOptions
from .converters.gif_converter import GifConverter
from .converters.mp4_converter import Mp4Converter
from .converters.webm_converter import WebmConverter
from .converters.apng_converter import ApngConverter
from .converters.hevc_converter import HevcConverter
from .converters.av1_converter import Av1Converter


class VideoConverter:
    """
    Main video converter that handles all supported formats.
    
    This class provides a unified interface for converting videos to different formats,
    with professional-quality optimized settings.
    """
    
    def __init__(self):
        # Initialize all format converters
        self._converters: Dict[Format, BaseConverter] = {
            Format.GIF: GifConverter(),
            Format.MP4: Mp4Converter(),
            Format.WEBM: WebmConverter(),
            Format.APNG: ApngConverter(),
            Format.HEVC: HevcConverter(),
            Format.AV1: Av1Converter(),
        }
    
    def get_supported_formats(self) -> list[Format]:
        """Get list of supported output formats."""
        return list(self._converters.keys())
    
    def convert(
        self,
        input_path: str,
        output_path: str,
        format_type: Format,
        **kwargs
    ) -> str:
        """
        Convert a video file to the specified format.
        
        Args:
            input_path: Path to the input video file
            output_path: Path for the output file
            format_type: Target format
            **kwargs: Additional conversion options
            
        Returns:
            Path to the converted file
            
        Raises:
            ValueError: If format is not supported
            FileNotFoundError: If input file doesn't exist
        """
        if format_type not in self._converters:
            supported_formats = [f.value for f in self.get_supported_formats()]
            raise ValueError(
                f"Unsupported format: {format_type.value}. "
                f"Supported formats: {', '.join(supported_formats)}"
            )
        
        # Create conversion options
        options = ConversionOptions(
            input_path=input_path,
            output_path=output_path,
            **kwargs
        )
        
        # Get the appropriate converter and perform conversion
        converter = self._converters[format_type]
        return converter.convert(options)
    
    def convert_with_progress(
        self,
        input_path: str,
        output_path: str,
        format_type: Format,
        progress_callback: Optional[Callable[[str, float, Optional[str]], None]] = None,
        **kwargs
    ) -> str:
        """
        Convert a video with progress tracking.
        
        Args:
            input_path: Path to the input video file
            output_path: Path for the output file
            format_type: Target format
            progress_callback: Callback function for progress updates
            **kwargs: Additional conversion options
            
        Returns:
            Path to the converted file
        """
        kwargs['on_progress'] = progress_callback
        return self.convert(input_path, output_path, format_type, **kwargs)
    
    def get_converter(self, format_type: Format) -> BaseConverter:
        """Get the converter for a specific format."""
        if format_type not in self._converters:
            raise ValueError(f"Unsupported format: {format_type.value}")
        return self._converters[format_type]
    
    def get_output_extension(self, format_type: Format) -> str:
        """Get the file extension for a format."""
        converter = self.get_converter(format_type)
        return converter.get_file_extension()
    
    def quick_convert_to_gif(
        self,
        input_path: str,
        output_path: Optional[str] = None,
        fps: int = 15,
        width: Optional[int] = None,
        height: Optional[int] = None,
        should_loop: bool = True,
        progress_callback: Optional[Callable[[str, float, Optional[str]], None]] = None
    ) -> str:
        """
        Quick GIF conversion with common settings.
        
        Args:
            input_path: Path to input video
            output_path: Output path (auto-generated if None)
            fps: Frame rate for GIF
            width: Width (maintains aspect ratio if height not specified)
            height: Height (maintains aspect ratio if width not specified)
            should_loop: Whether GIF should loop
            progress_callback: Progress callback function
            
        Returns:
            Path to converted GIF
        """
        if not output_path:
            output_path = self._converters[Format.GIF].get_output_path(input_path)
        
        return self.convert_with_progress(
            input_path=input_path,
            output_path=output_path,
            format_type=Format.GIF,
            fps=fps,
            width=width,
            height=height,
            should_crop=bool(width or height),
            should_loop=should_loop,
            progress_callback=progress_callback
        )
    
    def quick_convert_to_mp4(
        self,
        input_path: str,
        output_path: Optional[str] = None,
        fps: int = 30,
        width: Optional[int] = None,
        height: Optional[int] = None,
        should_mute: bool = False,
        progress_callback: Optional[Callable[[str, float, Optional[str]], None]] = None
    ) -> str:
        """
        Quick MP4 conversion with common settings.
        
        Args:
            input_path: Path to input video
            output_path: Output path (auto-generated if None)
            fps: Frame rate
            width: Width
            height: Height
            should_mute: Whether to remove audio
            progress_callback: Progress callback function
            
        Returns:
            Path to converted MP4
        """
        if not output_path:
            output_path = self._converters[Format.MP4].get_output_path(input_path)
        
        return self.convert_with_progress(
            input_path=input_path,
            output_path=output_path,
            format_type=Format.MP4,
            fps=fps,
            width=width,
            height=height,
            should_crop=bool(width or height),
            should_mute=should_mute,
            progress_callback=progress_callback
        )
