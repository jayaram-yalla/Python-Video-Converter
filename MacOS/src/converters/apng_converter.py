"""APNG converter for lossless animated images."""

from typing import List

from ..base_converter import BaseConverter
from ..video_types import ConversionOptions, Format


class ApngConverter(BaseConverter):
    """
    APNG (Animated PNG) converter.
    
    APNG conversion for lossless animation:
    ffmpeg -i input.mov -vf fps=30,scale=480:320:flags=lanczos -plays 0 output.apng
    """
    
    def __init__(self):
        super().__init__(Format.APNG)
    
    def get_file_extension(self) -> str:
        return "apng"
    
    def get_format_args(self, options: ConversionOptions) -> List[str]:
        """Get APNG-specific FFmpeg arguments."""
        # Video filter for FPS and scaling
        vf_parts = [f'fps={options.fps}']
        if options.should_crop and options.width and options.height:
            vf_parts.append(f'scale={options.width}:{options.height}:flags=lanczos')
        
        args = [
            '-vf', ','.join(vf_parts),
            '-f', 'apng'  # Force APNG format
        ]
        
        # Loop settings (APNG uses -plays instead of -loop)
        # 0 = forever, 1 = no loop
        plays_value = '0' if options.should_loop else '1'
        args.extend(['-plays', plays_value])
        
        return args
