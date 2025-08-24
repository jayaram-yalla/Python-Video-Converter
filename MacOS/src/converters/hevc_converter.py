"""HEVC converter for high-efficiency video compression."""

from typing import List

from ..base_converter import BaseConverter
from ..video_types import ConversionOptions, Format


class HevcConverter(BaseConverter):
    """
    HEVC (H.265) converter.
    
    H.265/HEVC conversion for maximum compression:
    ffmpeg -i input.mov -r 30 -c:v libx265 -c:a libopus -preset medium -tag:v hvc1 output.mp4
    """
    
    def __init__(self):
        super().__init__(Format.HEVC)
    
    def get_file_extension(self) -> str:
        return "mp4"  # HEVC typically uses .mp4 container
    
    def get_format_args(self, options: ConversionOptions) -> List[str]:
        """Get HEVC-specific FFmpeg arguments."""
        args = [
            # Video codec settings
            '-c:v', 'libx265',  # HEVC/H.265 video codec
            '-preset', 'medium',  # Encoding speed/quality tradeoff
            '-crf', '28',  # Quality setting (slightly higher than H.264 due to better compression)
            '-r', str(options.fps),  # Frame rate
            '-tag:v', 'hvc1',  # Metadata tag for macOS compatibility
        ]
        
        # Audio codec settings (if not muted)
        if not options.should_mute:
            args.extend([
                '-c:a', 'libopus',  # Opus audio codec (high quality, low bitrate)
                '-b:a', '128k'  # Audio bitrate
            ])
        
        # Pixel format
        args.extend(['-pix_fmt', 'yuv420p'])
        
        # Fast start for web streaming
        args.extend(['-movflags', '+faststart'])
        
        return args
