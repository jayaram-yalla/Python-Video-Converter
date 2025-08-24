"""MP4 converter with H.264 optimization."""

from typing import List

from ..base_converter import BaseConverter
from ..video_types import ConversionOptions, Format


class Mp4Converter(BaseConverter):
    """
    MP4 converter using H.264 encoding.
    
    H.264 MP4 conversion with web optimization:
    ffmpeg -i input.mov -r 30 -s 1280x720 -ss 0 -to 10 output.mp4
    """
    
    def __init__(self):
        super().__init__(Format.MP4)
    
    def get_file_extension(self) -> str:
        return "mp4"
    
    def get_format_args(self, options: ConversionOptions) -> List[str]:
        """Get MP4-specific FFmpeg arguments."""
        args = [
            '-c:v', 'libx264',  # H.264 video codec
            '-preset', 'medium',  # Encoding speed/quality tradeoff
            '-crf', '23',  # Quality setting (lower = better quality)
            '-r', str(options.fps)  # Frame rate
        ]
        
        # Audio codec (copy if not muted)
        if not options.should_mute:
            args.extend(['-c:a', 'aac', '-b:a', '128k'])
        
        # Pixel format for compatibility
        args.extend(['-pix_fmt', 'yuv420p'])
        
        # Fast start for web streaming
        args.extend(['-movflags', '+faststart'])
        
        return args
