"""Command-line interface for the Python Video Converter.

Created by Jayaram Yalla
LinkedIn: https://www.linkedin.com/in/jayaramyalla/
"""

import os
import sys
from pathlib import Path
from typing import Optional

import click
from tqdm import tqdm

from .video_converter import VideoConverter
from .video_types import Format, ConversionOptions
from .utils.ffmpeg_utils import get_video_info
from .utils.system_check import check_system_dependencies


# Progress bar for CLI
class CliProgressTracker:
    def __init__(self):
        self.pbar: Optional[tqdm] = None
        self.current_action = ""
    
    def __call__(self, action: str, progress: float, estimate: Optional[str] = None) -> None:
        """Progress callback for CLI."""
        if action != self.current_action:
            if self.pbar:
                self.pbar.close()
            
            self.current_action = action
            desc = f"{action}"
            if estimate:
                desc += f" (ETA: {estimate})"
            
            self.pbar = tqdm(
                total=100,
                desc=desc,
                unit="%",
                bar_format="{l_bar}{bar}| {percentage:3.0f}% {postfix}"
            )
        
        if self.pbar:
            progress_percent = int(progress * 100)
            self.pbar.n = progress_percent
            if estimate:
                self.pbar.set_postfix_str(f"ETA: {estimate}")
            self.pbar.refresh()
            
            if progress >= 1.0:
                self.pbar.close()
                self.pbar = None


def validate_format(ctx, param, value):
    """Validate the format parameter."""
    if value is None:
        return None
    
    try:
        return Format(value.lower())
    except ValueError:
        supported = [f.value for f in Format]
        raise click.BadParameter(
            f"Invalid format '{value}'. Supported formats: {', '.join(supported)}"
        )


def validate_file_exists(ctx, param, value):
    """Validate that input file exists."""
    if value and not os.path.exists(value):
        raise click.BadParameter(f"File not found: {value}")
    return value


@click.group()
@click.version_option(version="1.0.0")
@click.option('--skip-deps-check', is_flag=True, help='Skip dependency check')
@click.pass_context
def cli(ctx, skip_deps_check):
    """Python Video Converter - FFmpeg-based video conversion tool.
    
    Created by Jayaram Yalla (https://www.linkedin.com/in/jayaramyalla/)
    """
    # Ensure context object exists
    ctx.ensure_object(dict)
    
    if not skip_deps_check:
        print("🔍 Checking system dependencies...")
        if not check_system_dependencies(auto_install=False):
            print("\n❌ Required dependencies are missing!")
            print("💡 To auto-install dependencies, run:")
            print("   python -m src.cli --help  # then add --auto-install flag")
            print("\n🛠️  Or manually install FFmpeg:")
            print("   macOS: brew install ffmpeg")
            print("   Ubuntu: sudo apt install ffmpeg")
            
            if not click.confirm("Continue anyway?", default=False):
                raise click.Abort()
        else:
            print("✅ All dependencies available!")
    
    ctx.obj['deps_checked'] = True


@cli.command()
@click.argument('input_file', callback=validate_file_exists)
@click.argument('output_file', required=False)
@click.option(
    '--format', '-f',
    callback=validate_format,
    help='Output format (gif, mp4, webm, apng, hevc, av1)'
)
@click.option('--fps', default=30, help='Frame rate (default: 30)')
@click.option('--width', '-w', type=int, help='Output width')
@click.option('--height', '-h', type=int, help='Output height')
@click.option('--start', '-s', type=float, default=0.0, help='Start time in seconds')
@click.option('--end', '-e', type=float, help='End time in seconds')
@click.option('--mute', is_flag=True, help='Remove audio')
@click.option('--no-loop', is_flag=True, help='Disable looping for GIF/APNG')
@click.option('--lossy', is_flag=True, help='Use lossy compression for GIF')
@click.option('--quiet', '-q', is_flag=True, help='Suppress progress output')
def convert(
    input_file: str,
    output_file: Optional[str],
    format: Optional[Format],
    fps: int,
    width: Optional[int],
    height: Optional[int],
    start: float,
    end: Optional[float],
    mute: bool,
    no_loop: bool,
    lossy: bool,
    quiet: bool
):
    """Convert video to different formats."""
    
    # Determine output format
    if not format:
        if output_file:
            # Try to determine format from output file extension
            ext = Path(output_file).suffix.lower().lstrip('.')
            try:
                format = Format(ext)
            except ValueError:
                click.echo(f"Error: Cannot determine format from extension '.{ext}'")
                click.echo("Please specify format with --format option")
                sys.exit(1)
        else:
            click.echo("Error: Must specify either output file or --format option")
            sys.exit(1)
    
    # Generate output filename if not provided
    if not output_file:
        converter = VideoConverter()
        output_file = converter.get_converter(format).get_output_path(input_file)
    
    try:
        # Setup progress tracking
        progress_callback = None if quiet else CliProgressTracker()
        
        # Create converter and convert
        converter = VideoConverter()
        
        click.echo(f"Converting {input_file} to {format.value.upper()}...")
        if not quiet:
            click.echo(f"Output: {output_file}")
        
        result_path = converter.convert_with_progress(
            input_path=input_file,
            output_path=output_file,
            format_type=format,
            fps=fps,
            width=width,
            height=height,
            start_time=start,
            end_time=end,
            should_crop=bool(width or height or start > 0 or end),
            should_mute=mute,
            should_loop=not no_loop,
            lossy_compression=lossy,
            progress_callback=progress_callback
        )
        
        click.echo(f"✅ Conversion complete: {result_path}")
        
        # Show file size
        if os.path.exists(result_path):
            size_mb = os.path.getsize(result_path) / (1024 * 1024)
            click.echo(f"📁 File size: {size_mb:.2f} MB")
            
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('input_file', callback=validate_file_exists)
def info(input_file: str):
    """Display information about a video file."""
    try:
        video_info = get_video_info(input_file)
        
        click.echo(f"📹 Video Information for: {input_file}")
        click.echo(f"   Dimensions: {video_info.width}x{video_info.height}")
        click.echo(f"   Duration: {video_info.duration:.2f} seconds")
        click.echo(f"   FPS: {video_info.fps:.2f}")
        click.echo(f"   Encoding: {video_info.encoding or 'Unknown'}")
        click.echo(f"   Has Audio: {'Yes' if video_info.has_audio else 'No'}")
        
        # File size
        if os.path.exists(input_file):
            size_mb = os.path.getsize(input_file) / (1024 * 1024)
            click.echo(f"   File Size: {size_mb:.2f} MB")
            
    except Exception as e:
        click.echo(f"❌ Error reading video info: {e}", err=True)
        sys.exit(1)


@cli.command()
def formats():
    """List supported output formats."""
    click.echo("🎬 Supported Output Formats:")
    
    format_descriptions = {
        Format.GIF: "Animated GIF with palette optimization",
        Format.MP4: "H.264 video in MP4 container",
        Format.WEBM: "VP9 video in WebM container",
        Format.APNG: "Animated PNG",
        Format.HEVC: "H.265/HEVC video in MP4 container",
        Format.AV1: "AV1 video in MP4 container"
    }
    
    for format_type in Format:
        description = format_descriptions.get(format_type, "")
        click.echo(f"   {format_type.value.upper():6} - {description}")


@cli.command()
@click.argument('source_path', type=click.Path(exists=True))
@click.argument('output_dir', type=click.Path())
@click.option('--format', 'target_format', 
              type=click.Choice([f.value for f in Format], case_sensitive=False),
              default='mp4', help='Target format for conversion')
@click.option('--fps', type=int, default=30, help='Frame rate')
@click.option('-w', '--width', type=int, help='Output width')
@click.option('-h', '--height', type=int, help='Output height')
@click.option('--recursive/--no-recursive', default=True, 
              help='Search subdirectories recursively')
@click.option('--preserve-structure/--flatten', default=True,
              help='Preserve directory structure in output')
@click.option('--overwrite', is_flag=True, 
              help='Overwrite existing files')
@click.option('--dry-run', is_flag=True,
              help='Show what would be processed without converting')
@click.option('-q', '--quiet', is_flag=True, help='Suppress progress output')
def batch(source_path: str, output_dir: str, target_format: str, fps: int, 
          width: int, height: int, recursive: bool, preserve_structure: bool,
          overwrite: bool, dry_run: bool, quiet: bool):
    """
    Batch convert video files from a directory or single file.
    
    SOURCE_PATH can be a single video file or a directory containing video files.
    OUTPUT_DIR is the directory where converted files will be saved.
    
    Examples:
    
    \b
    # Convert all videos in a folder to MP4
    python -m src.cli batch /path/to/videos /path/to/output --format mp4
    
    \b
    # Convert single file
    python -m src.cli batch video.mov /path/to/output --format gif --fps 15
    
    \b
    # Convert folder recursively, preserving structure
    python -m src.cli batch /videos /output --format webm --recursive
    
    \b
    # Flatten output structure
    python -m src.cli batch /videos /output --format mp4 --flatten
    """
    from .utils.batch_processor import BatchProcessor
    from .video_types import Format
    import time
    
    # Initialize batch processor
    processor = BatchProcessor()
    format_enum = Format(target_format.lower())
    
    # Find video files
    try:
        video_files = processor.find_video_files(source_path, recursive)
        
        if not video_files:
            click.echo("❌ No video files found in the specified path.", err=True)
            sys.exit(1)
        
        click.echo(f"🔍 Found {len(video_files)} video file(s)")
        
        # Prepare batch
        batch_items = processor.prepare_batch(
            source_path=source_path,
            output_dir=output_dir,
            target_format=format_enum,
            preserve_structure=preserve_structure,
            overwrite=overwrite
        )
        
        if dry_run:
            click.echo("\n📋 Batch Preview (--dry-run):")
            for i, item in enumerate(batch_items, 1):
                status_icon = "⏭️" if item.status == "skipped" else "▶️"
                click.echo(f"  {i:3d}. {status_icon} {item.relative_path}")
                click.echo(f"       Input:  {item.input_path}")
                click.echo(f"       Output: {item.output_path}")
                if item.status == "skipped":
                    click.echo(f"       Status: Skipped (file exists)")
                click.echo()
            return
        
        # Show what will be processed
        pending_items = [item for item in batch_items if item.status == "pending"]
        skipped_items = [item for item in batch_items if item.status == "skipped"]
        
        if skipped_items:
            click.echo(f"⏭️  Skipping {len(skipped_items)} existing file(s)")
        
        if not pending_items:
            click.echo("✅ All files already exist. Use --overwrite to reconvert.")
            return
        
        click.echo(f"🎬 Converting {len(pending_items)} file(s) to {target_format.upper()}")
        
        # Set up progress tracking
        if not quiet:
            current_progress_bar = None
            
            def batch_progress_callback(progress):
                nonlocal current_progress_bar
                
                # Create or update progress bar for current file
                if current_progress_bar is None or getattr(current_progress_bar, 'disable', False):
                    current_progress_bar = tqdm(
                        total=100,
                        desc=f"[{progress.files_completed + 1}/{progress.total_files}] {os.path.basename(progress.current_file)}",
                        unit="%",
                        leave=True
                    )
                
                # Update progress
                new_progress = int(progress.current_file_progress * 100)
                if hasattr(current_progress_bar, 'n'):
                    current_progress_bar.update(new_progress - current_progress_bar.n)
                
                if progress.current_file_progress >= 1.0:
                    if hasattr(current_progress_bar, 'close'):
                        current_progress_bar.close()
                    current_progress_bar = None
                    click.echo(f"✅ {progress.current_action}: {os.path.basename(progress.current_file)}")
        else:
            batch_progress_callback = None
        
        # Process batch
        conversion_options = {
            'format': target_format,
            'fps': fps,
            'width': width,
            'height': height
        }
        
        start_time = time.time()
        results = processor.process_batch(conversion_options, batch_progress_callback)
        processing_time = time.time() - start_time
        
        # Show results
        click.echo(f"\n📊 Batch Processing Complete")
        click.echo(f"   Total files: {results['total_files']}")
        click.echo(f"   ✅ Completed: {results['completed']}")
        click.echo(f"   ❌ Failed: {results['failed']}")
        click.echo(f"   ⏭️ Skipped: {results['skipped']}")
        click.echo(f"   ⏱️ Processing time: {processing_time:.1f}s")
        
        if results['errors']:
            click.echo(f"\n❌ Errors encountered:")
            for error in results['errors']:
                click.echo(f"   • {error}")
        
        if results['failed'] > 0:
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"❌ Batch processing failed: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--install', is_flag=True, help='Automatically install missing dependencies')
@click.option('--create-script', is_flag=True, help='Create installation script')
def deps(install, create_script):
    """Check and manage system dependencies."""
    from .utils.system_check import SystemChecker
    
    checker = SystemChecker()
    
    if create_script:
        script_path = checker.create_dependency_installer_script()
        click.echo(f"📜 Created installer script: {script_path}")
        click.echo(f"   Run: ./{script_path}")
        return
    
    click.echo("🔍 Checking system dependencies...")
    results = checker.check_all_dependencies(install_missing=install)
    
    if install:
        missing = [name for name, available in results.items() if not available]
        if missing:
            click.echo(f"\n❌ Failed to install: {', '.join(missing)}")
            click.echo("💡 Try running the installation script instead:")
            click.echo("   python -m src.cli deps --create-script")
        else:
            click.echo("\n✅ All dependencies installed successfully!")
    else:
        missing = [name for name, available in results.items() if not available]
        if missing:
            click.echo(f"\n💡 To install missing dependencies:")
            click.echo("   python -m src.cli deps --install")
            click.echo("   OR")
            click.echo("   python -m src.cli deps --create-script")


@cli.command()
@click.argument('input_file', callback=validate_file_exists)
@click.option('--fps', default=15, help='Frame rate for GIF (default: 15)')
@click.option('--width', '-w', type=int, help='Output width')
@click.option('--height', '-h', type=int, help='Output height')
@click.option('--no-loop', is_flag=True, help='Disable looping')
@click.option('--lossy', is_flag=True, help='Use lossy compression')
@click.option('--quiet', '-q', is_flag=True, help='Suppress progress output')
def gif(input_file: str, fps: int, width: Optional[int], height: Optional[int], 
        no_loop: bool, lossy: bool, quiet: bool):
    """Quick GIF conversion with optimized settings."""
    
    try:
        progress_callback = None if quiet else CliProgressTracker()
        
        converter = VideoConverter()
        output_path = converter.quick_convert_to_gif(
            input_path=input_file,
            fps=fps,
            width=width,
            height=height,
            should_loop=not no_loop,
            progress_callback=progress_callback
        )
        
        click.echo(f"✅ GIF created: {output_path}")
        
        if os.path.exists(output_path):
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            click.echo(f"📁 File size: {size_mb:.2f} MB")
            
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('input_file', callback=validate_file_exists)
@click.option('--fps', default=30, help='Frame rate (default: 30)')
@click.option('--width', '-w', type=int, help='Output width')
@click.option('--height', '-h', type=int, help='Output height')
@click.option('--mute', is_flag=True, help='Remove audio')
@click.option('--quiet', '-q', is_flag=True, help='Suppress progress output')
def mp4(input_file: str, fps: int, width: Optional[int], height: Optional[int], 
        mute: bool, quiet: bool):
    """Quick MP4 conversion with optimized settings."""
    
    try:
        progress_callback = None if quiet else CliProgressTracker()
        
        converter = VideoConverter()
        output_path = converter.quick_convert_to_mp4(
            input_path=input_file,
            fps=fps,
            width=width,
            height=height,
            should_mute=mute,
            progress_callback=progress_callback
        )
        
        click.echo(f"✅ MP4 created: {output_path}")
        
        if os.path.exists(output_path):
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            click.echo(f"📁 File size: {size_mb:.2f} MB")
            
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


def main():
    """Main entry point for the CLI."""
    cli()


if __name__ == '__main__':
    main()
