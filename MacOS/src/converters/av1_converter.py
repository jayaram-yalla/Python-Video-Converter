"""AV1 converter for next-generation video compression."""

from typing import List

from ..base_converter import BaseConverter
from ..video_types import ConversionOptions, Format


class Av1Converter(BaseConverter):
    """
    AV1 converter using libaom-av1 codec.
    
    AV1 conversion for maximum efficiency:
    ffmpeg -i input.mov -r 30 -c:v libaom-av1 -c:a libopus -crf 34 -b:v 0 
           -strict experimental -cpu-used 4 -row-mt 1 -tiles 2x2 output.mp4
    """
    
    def __init__(self):
        super().__init__(Format.AV1)
    
    def get_file_extension(self) -> str:
        return "mp4"  # AV1 typically uses .mp4 container
    
    def get_format_args(self, options: ConversionOptions) -> List[str]:
        """Get AV1-specific FFmpeg arguments."""
        args = [
            # Video codec settings
            '-c:v', 'libaom-av1',  # AV1 video codec
            '-crf', '34',  # Quality setting (higher than H.264/HEVC due to better compression)
            '-b:v', '0',  # Variable bitrate (CRF mode)
            '-r', str(options.fps),  # Frame rate
            '-strict', 'experimental',  # AV1 may be experimental in some FFmpeg builds
            
            # AV1 specific optimizations for speed
            '-cpu-used', '4',  # Speed setting (0-8, higher = faster encoding, lower quality)
            '-row-mt', '1',  # Enable row-based multi-threading
            '-tiles', '2x2',  # Tile configuration for parallel processing
            
            # Additional AV1 settings
            '-usage', 'good',  # Encoding mode
            '-arnr-maxframes', '7',  # Adaptive noise reduction
            '-arnr-strength', '5',
            '-aq-mode', '0'  # Adaptive quantization
        ]
        
        # Audio codec settings (if not muted)
        if not options.should_mute:
            args.extend([
                '-c:a', 'libopus',  # Opus audio codec
                '-b:a', '128k'  # Audio bitrate
            ])
        
        # Pixel format
        args.extend(['-pix_fmt', 'yuv420p'])
        
        # Fast start for web streaming
        args.extend(['-movflags', '+faststart'])
        
        return args
