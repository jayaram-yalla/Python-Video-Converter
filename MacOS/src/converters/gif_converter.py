"""GIF converter with palette generation for optimal quality."""

import os
from typing import List

from ..base_converter import TwoPassConverter
from ..video_types import ConversionOptions, Format
from ..utils.ffmpeg_utils import create_temp_file


class GifConverter(TwoPassConverter):
    """
    GIF converter that uses palette generation for high-quality output.
    
    Two-pass GIF conversion for optimal quality:
    1. Generate palette: ffmpeg -i input.mp4 -vf fps=30,scale=480:-1:flags=lanczos,palettegen palette.png
    2. Convert with palette: ffmpeg -i input.mp4 -i palette.png -filter_complex 'fps=30,scale=-1:-1:flags=lanczos[x]; [x][1:v]paletteuse' output.gif
    """
    
    def __init__(self):
        super().__init__(Format.GIF)
    
    def get_file_extension(self) -> str:
        return "gif"
    
    def get_format_args(self, options: ConversionOptions) -> List[str]:
        """Get basic GIF conversion arguments (fallback method)."""
        args = ['-r', str(options.fps)]
        
        # Video filter for FPS and scaling
        vf_parts = [f'fps={options.fps}']
        if options.should_crop and options.width and options.height:
            vf_parts.append(f'scale={options.width}:{options.height}:flags=lanczos')
        
        args.extend(['-vf', ','.join(vf_parts)])
        
        # Loop settings
        loop_value = '0' if options.should_loop else '-1'  # 0 = forever, -1 = no loop
        args.extend(['-loop', loop_value])
        
        return args
    
    def get_first_pass_args(self, options: ConversionOptions) -> tuple[List[str], str]:
        """Generate palette creation arguments."""
        palette_path = create_temp_file('.png')
        
        # Video filter for palette generation
        vf_parts = [f'fps={options.fps}']
        if options.should_crop and options.width and options.height:
            vf_parts.append(f'scale={options.width}:{options.height}:flags=lanczos')
        vf_parts.append('palettegen')
        
        args = ['-vf', ','.join(vf_parts)]
        
        return args, palette_path
    
    def get_second_pass_args(self, options: ConversionOptions, palette_path: str) -> List[str]:
        """Generate final GIF conversion arguments using the palette."""
        # Filter complex for using the generated palette
        vf_parts = [f'fps={options.fps}']
        if options.should_crop and options.width and options.height:
            vf_parts.append(f'scale={options.width}:{options.height}:flags=lanczos')
        
        filter_complex = f"{','.join(vf_parts)}[x]; [x][1:v]paletteuse"
        
        args = [
            '-i', palette_path,
            '-filter_complex', filter_complex
        ]
        
        # Loop settings
        loop_value = '0' if options.should_loop else '-1'
        args.extend(['-loop', loop_value])
        
        return args
    
    def convert(self, options: ConversionOptions) -> str:
        """Convert to GIF with optional compression."""
        # First, do the two-pass conversion
        output_path = super().convert(options)
        
        # Apply additional compression if requested
        if options.lossy_compression:
            self._compress_gif(output_path, options)
        
        return output_path
    
    def _compress_gif(self, gif_path: str, options: ConversionOptions) -> None:
        """Compress GIF using gifsicle if available."""
        try:
            import subprocess
            
            # Check if gifsicle is available
            subprocess.run(['gifsicle', '--version'], capture_output=True, check=True)
            
            # Compress the GIF
            cmd = ['gifsicle', '--batch']
            if options.lossy_compression:
                cmd.append('--lossy=50')
            cmd.append(gif_path)
            
            subprocess.run(cmd, check=True)
            
            if options.on_progress:
                options.on_progress("Compressing", 1.0, None)
                
        except (subprocess.CalledProcessError, FileNotFoundError):
            # Gifsicle not available, skip compression
            pass
