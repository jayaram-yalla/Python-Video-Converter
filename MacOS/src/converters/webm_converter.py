"""WebM converter with VP9 optimization."""

from typing import List

from ..base_converter import BaseConverter
from ..video_types import ConversionOptions, Format
from ..utils.ffmpeg_utils import get_cpu_count


class WebmConverter(BaseConverter):
    """
    WebM converter using VP9 video codec and Vorbis audio codec.
    
    VP9 WebM conversion for modern web browsers:
    ffmpeg -i input.mov -threads 7 -deadline good -b:v 1M -codec:v vp9 -codec:a vorbis 
           -ac 2 -strict -2 -r 30 output.webm
    """
    
    def __init__(self):
        super().__init__(Format.WEBM)
    
    def get_file_extension(self) -> str:
        return "webm"
    
    def get_format_args(self, options: ConversionOptions) -> List[str]:
        """Get WebM-specific FFmpeg arguments."""
        args = [
            # Video codec settings
            '-c:v', 'libvpx-vp9',  # VP9 video codec
            '-deadline', 'good',  # Encoding speed ('best' is slower but slightly better)
            '-b:v', '1M',  # Video bitrate
            '-crf', '30',  # Quality setting for VP9
            '-r', str(options.fps),  # Frame rate
            
            # Multi-threading
            '-threads', str(get_cpu_count()),
            
            # VP9 specific optimizations
            '-tile-columns', '1',
            '-tile-rows', '0',
            '-frame-parallel', '1',
            '-auto-alt-ref', '1',
            '-lag-in-frames', '25'
        ]
        
        # Audio codec settings (if not muted)
        if not options.should_mute:
            args.extend([
                '-c:a', 'libvorbis',  # Vorbis audio codec
                '-ac', '2',  # Stereo audio
                '-b:a', '128k',  # Audio bitrate
                '-strict', '-2'  # Needed because vorbis is experimental
            ])
        
        return args
