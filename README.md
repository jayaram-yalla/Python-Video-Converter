# 🎬 Python Video Converter

A powerful FFmpeg-based video converter with GUI and CLI interfaces, supporting multiple video formats with optimized settings for web, social media, and archival use.

**Created by [Jayaram Yalla](https://www.linkedin.com/in/jayaramyalla/)**

---

## 🌟 Features

### 📹 **Multiple Format Support**
- **GIF** - High-quality animated GIFs with palette optimization
- **MP4** - H.264 encoded video with web optimization  
- **WebM** - VP9 encoded video for modern web browsers
- **APNG** - Animated PNG with lossless quality
- **HEVC** - H.265 encoded video for smaller file sizes
- **AV1** - Next-generation codec for maximum compression efficiency

### ⚡ **Performance & Quality**
- Two-pass GIF conversion with palette generation
- Optimized encoding settings for each format
- Multi-threaded processing
- Real-time progress tracking with time estimates
- Hardware acceleration support (when available)
- Conversion cancellation support

### 🖥️ **User Interfaces**
- **Modern GUI** with CustomTkinter for beautiful, responsive interface
- **Command-line interface** for automation and batch processing
- **Python API** for integration into other projects
- Cross-platform support (macOS and Windows)

### 🎯 **Advanced Features**
- Batch processing support
- Video trimming and cropping
- Audio muting options
- Custom resolution presets (480p, 720p, 1080p, 4K)
- Auto-resolution detection from source video
- Editable dropdown menus for resolution and FPS
- Dark mode support with system theme detection

---

## 🚀 Quick Start

### Choose Your Platform:

#### 🍎 **macOS Users**
```bash
cd MacOS/
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-gui.txt

# Launch GUI
python src/gui_launcher.py

# Or use CLI
python -m src.cli --help
```

#### 🪟 **Windows Users**
```cmd
cd WINDOWS\
setup_windows.bat

# Launch GUI
launch_gui.bat

# Or use CLI
launch_cli.bat --help
```

---

## 💻 Usage Examples

### 🔄 Batch Processing (NEW!)

Process multiple video files efficiently with both GUI and CLI:

**GUI Batch Processing:**
1. Click "📁 Folder" button to select a folder containing videos
2. Choose your output format and settings
3. Configure batch options:
   - ✅ **Recursive**: Include videos in subdirectories
   - ✅ **Preserve Structure**: Maintain folder structure in output
   - ✅ **Overwrite**: Replace existing files
4. Click "Convert" - see progress for each file and overall batch

**CLI Batch Processing:**
```bash
# Convert all videos in a folder
python -m src.cli batch /Users/videos /Users/output --format mp4

# With custom settings and preview
python -m src.cli batch /Users/videos /Users/output --format gif --fps 15 --width 480 --dry-run

# Recursive processing with structure preservation
python -m src.cli batch /Users/projects /Users/converted --format webm --recursive --preserve-structure
```

**Supported Extensions:** `.mp4`, `.mov`, `.avi`, `.mkv`, `.webm`, `.flv`, `.wmv`, `.m4v`, `.3gp`, `.mpg`, `.mpeg`, `.ts`, `.mts`, `.m2ts`, `.vob`, `.ogv`, `.asf`, `.rm`, `.rmvb`, `.divx`, `.xvid`

### GUI Interface
- **📄📁 File & Folder Selection**: Choose single files or entire folders containing videos
- **🔄 Batch Processing**: Convert multiple files with one click, including subdirectories
- **Format Selection**: Choose from 6 optimized output formats
- **Resolution Presets**: Quick buttons for common resolutions (480p, 720p, 1080p, 4K)
- **Smart Options**: Recursive search, structure preservation, overwrite control
- **Auto-Detection**: Automatically detect input video properties
- **Real-time Progress**: See conversion progress with time estimates for individual and batch operations

### Command Line Interface
```bash
# Quick single file conversions
python -m src.cli gif input.mp4 output.gif --fps 15 --width 480
python -m src.cli mp4 input.mov output.mp4 --fps 30
python -m src.cli webm input.mp4 output.webm --fps 24

# 📁 Batch processing (NEW!)
python -m src.cli batch /path/to/videos /path/to/output --format mp4      # Convert entire folder
python -m src.cli batch video.mov /output --format gif --fps 15          # Single file via batch
python -m src.cli batch /videos /output --format webm --recursive        # Include subdirectories
python -m src.cli batch /videos /output --format mp4 --flatten           # Flatten output structure
python -m src.cli batch /videos /output --format gif --dry-run           # Preview without converting
python -m src.cli batch /videos /output --format mp4 --overwrite         # Overwrite existing files

# Get video information
python -m src.cli info video.mp4

# List all supported formats
python -m src.cli formats
```

### Python API
```python
from src.video_converter import VideoConverter
from src.video_types import Format, ConversionOptions

# Initialize converter
converter = VideoConverter()

# Create conversion options
options = ConversionOptions(
    input_path="input.mp4",
    output_path="output.gif",
    fps=15,
    width=480,
    height=320,
    should_loop=True
)

# Convert with progress tracking
def on_progress(stage, progress, time_remaining):
    print(f"{stage}: {progress:.1%} - {time_remaining}s remaining")

options.on_progress = on_progress
result = converter.convert(Format.GIF, options)
```

---

## 🔧 Installation Requirements

### System Requirements
- **Python 3.8+** (Python 3.10+ recommended)
- **FFmpeg** (automatically detected or installable via CLI)
- **4GB RAM minimum** (8GB+ recommended for 4K videos)
- **1GB free disk space**

### Platform-Specific Requirements

#### macOS
- macOS 10.14+ (Mojave or later)
- Xcode Command Line Tools (for some dependencies)
- Homebrew (recommended for FFmpeg installation)

#### Windows  
- Windows 10 (version 1903+) or Windows 11
- Visual C++ Redistributable (usually pre-installed)
- Package manager: Chocolatey, Scoop, or winget (optional)

---

## 📊 Format Comparison

| Format | Quality | File Size | Encoding Speed | Use Case |
|--------|---------|-----------|----------------|----------|
| **GIF** | Good | Medium | Fast | Social media, animations |
| **MP4** | Excellent | Small | Fast | General purpose, web |
| **WebM** | Excellent | Small | Medium | Modern web browsers |
| **APNG** | Perfect | Large | Fast | Lossless animations |
| **HEVC** | Excellent | Very Small | Slow | High compression needs |
| **AV1** | Outstanding | Smallest | Very Slow | Next-gen streaming |

---

## 🔍 Dependency Management

### Automatic Detection
The application automatically detects and helps install required dependencies:

```bash
# Check system dependencies
python -m src.cli deps

# Auto-install missing dependencies  
python -m src.cli deps --install

# Create installation script
python -m src.cli deps --create-script
```

### Manual Installation

#### FFmpeg
```bash
# macOS
brew install ffmpeg

# Windows (Chocolatey)
choco install ffmpeg

# Windows (Scoop)  
scoop install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg
```

#### Gifsicle (Optional - for GIF optimization)
```bash
# macOS
brew install gifsicle

# Windows (Chocolatey)
choco install gifsicle

# Ubuntu/Debian
sudo apt install gifsicle
```

---

## 🎨 GUI Features

### Modern Interface
- **CustomTkinter** for modern, native-looking interface
- **Dark/Light mode** automatic detection
- **High DPI support** for 4K displays
- **Responsive design** that adapts to window size

### User Experience
- **Editable dropdowns** for width, height, and FPS
- **Resolution preset buttons** (480p, 720p, 1080p, 4K)
- **Auto-resolution detection** from input video
- **Progress visualization** with cancellation support
- **Error handling** with user-friendly messages

### Attribution
- **Created by** attribution visible in GUI footer
- **LinkedIn profile** link for easy contact
- **Professional presentation** suitable for distribution

---

## 🛠️ Development

### Project Architecture
- **Modular design** with separate converters for each format
- **Type-safe** with comprehensive type hints
- **Error handling** with graceful degradation
- **Progress tracking** with callback system
- **Cross-platform** compatibility layer

### Code Quality
- **Comprehensive documentation** with examples
- **Clean separation** of GUI, CLI, and core logic
- **Extensible design** for adding new formats
- **Professional coding standards**

---

## 📈 Performance Tips

### For Best Quality
- Use **HEVC** for archival storage (best compression)
- Use **AV1** for future-proof streaming
- Use **two-pass GIF** conversion for animations
- Set appropriate **CRF values** for quality/size balance

### For Speed
- Use **MP4** for general conversion (fastest)
- Enable **hardware acceleration** when available
- Use **medium** or **fast** presets for H.264/HEVC
- Process multiple files in **parallel batches**

### For Web Use
- Use **MP4** with `faststart` flag (immediate playback)
- Use **WebM** for modern browsers
- Optimize **resolution** for target device
- Consider **progressive download** for large files

---

## 📁 Advanced Batch Processing

### Batch Options Explained

| Option | CLI Flag | GUI Control | Description |
|--------|----------|-------------|-------------|
| **Recursive** | `--recursive` / `--no-recursive` | ✅ Checkbox | Search subdirectories for video files |
| **Preserve Structure** | `--preserve-structure` / `--flatten` | ✅ Checkbox | Maintain original folder hierarchy in output |
| **Overwrite Files** | `--overwrite` | ✅ Checkbox | Replace existing output files |
| **Dry Run** | `--dry-run` | N/A | Preview what would be processed (CLI only) |
| **Quiet Mode** | `--quiet` | N/A | Suppress progress output (CLI only) |

### Batch Processing Workflow

1. **Discovery**: Scan input path for supported video files
2. **Validation**: Check file accessibility and output path permissions
3. **Preparation**: Generate output paths based on structure settings
4. **Processing**: Convert files sequentially with progress tracking
5. **Completion**: Display comprehensive results summary

### Supported Video Extensions

The batch processor automatically detects these video file formats:

**Common Formats**: `.mp4`, `.mov`, `.avi`, `.mkv`, `.webm`, `.flv`, `.wmv`
**Additional Formats**: `.m4v`, `.3gp`, `.mpg`, `.mpeg`, `.ts`, `.mts`, `.m2ts`
**Professional Formats**: `.vob`, `.ogv`, `.asf`, `.rm`, `.rmvb`, `.divx`, `.xvid`

### Batch Performance Tips

- **Sequential Processing**: Files are processed one at a time for stability
- **Progress Tracking**: Real-time updates for each file and overall batch
- **Error Recovery**: Failed files don't stop the entire batch
- **Memory Efficient**: Low memory footprint regardless of batch size
- **Cancellation**: Users can cancel batch processing at any time

---

## 🔧 Troubleshooting

### Common Issues

#### FFmpeg Not Found
```bash
# Check if FFmpeg is installed
ffmpeg -version

# Install on macOS
brew install ffmpeg

# Install on Windows (Chocolatey)
choco install ffmpeg

# Or use the built-in dependency installer
python -m src.cli deps --install
```

#### GUI Dependencies Missing
```bash
# For macOS/Linux
pip install -r requirements-gui.txt

# For Windows
pip install customtkinter darkdetect python-vlc
```

#### Virtual Environment Issues
```bash
# Ensure you're in the correct directory
cd MacOS/  # or WINDOWS/

# Recreate virtual environment if corrupted
rm -rf venv  # or rmdir /s venv on Windows
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
pip install -r requirements-gui.txt
```

#### Performance Issues
- **For large files**: Use lower resolution or faster presets
- **For batch processing**: Process files sequentially, not in parallel
- **Memory usage**: Close other applications during conversion
- **Disk space**: Ensure adequate free space (2x source file size recommended)

#### Path Issues on Windows
- Use forward slashes (`/`) or escape backslashes (`\\`) in paths
- Avoid spaces in file paths when possible
- Use quotes around paths with spaces: `"C:\My Videos\file.mp4"`

### Getting Help

1. **Check Dependencies**: Run `python -m src.cli deps` first
2. **Enable Verbose Output**: Use `--verbose` flag for detailed error messages
3. **Test with Simple File**: Try conversion with a small test video first
4. **Check Logs**: Look for error messages in terminal output
5. **Contact Creator**: Reach out via [LinkedIn](https://www.linkedin.com/in/jayaramyalla/)

---

## ❓ Frequently Asked Questions

### General Usage

**Q: Which format should I choose for my videos?**
A: 
- **MP4**: Best for general use, web, and social media
- **GIF**: For short animations and social media
- **WebM**: For modern web browsers and smaller file sizes
- **HEVC**: For archival storage with maximum compression
- **AV1**: For future-proof streaming with best compression
- **APNG**: For lossless animations with transparency

**Q: How do I process multiple videos at once?**
A: Use the batch processing feature:
- **GUI**: Click "📁 Folder" and select your video folder
- **CLI**: Use `python -m src.cli batch /path/to/videos /output --format mp4`

**Q: Can I preview what will be converted before starting?**
A: Yes! Use the `--dry-run` flag in CLI: `python -m src.cli batch /videos /output --format gif --dry-run`

### Performance & Quality

**Q: How can I make conversions faster?**
A: 
- Use **MP4** format (fastest encoding)
- Lower the **resolution** or **FPS**
- Use **medium** or **fast** H.264 presets
- Close other applications to free up CPU/memory

**Q: How can I get the best quality?**
A: 
- Use **HEVC** for best compression ratio
- Use **AV1** for cutting-edge quality
- For GIFs, use **two-pass conversion** (automatic)
- Set **higher CRF values** for better quality

**Q: Why are my converted files larger than expected?**
A: 
- **APNG** files are always large (lossless format)
- **High FPS** increases file size significantly
- **High resolution** exponentially increases file size
- Try **HEVC** or **AV1** for better compression

### Technical Issues

**Q: The GUI won't start. What should I do?**
A: 
1. Ensure GUI dependencies are installed: `pip install -r requirements-gui.txt`
2. Check if you're in the correct virtual environment
3. Try running: `python src/gui_launcher.py` from the platform directory

**Q: I get "FFmpeg not found" errors. How do I fix this?**
A: 
1. Run: `python -m src.cli deps` to check dependencies
2. Install FFmpeg: `python -m src.cli deps --install`
3. Or manually: `brew install ffmpeg` (macOS) or `choco install ffmpeg` (Windows)

**Q: Batch processing stops after one failed file. Is this normal?**
A: No! Batch processing should continue even if some files fail. Check:
- File permissions and disk space
- Supported file formats
- Run with `--verbose` flag for detailed error messages

---

## 🤝 Contributing

This project is created and maintained by **Jayaram Yalla**. 

### Contact & Social
- **LinkedIn**: [https://www.linkedin.com/in/jayaramyalla/](https://www.linkedin.com/in/jayaramyalla/)
- **Creator**: Jayaram Yalla

### Development Guidelines
- Follow existing code style and patterns
- Add comprehensive documentation for new features
- Test on both macOS and Windows platforms
- Maintain backward compatibility when possible

---

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details.

---

## 🎯 Version Information

- **Version**: 1.0.0
- **Platform Support**: macOS, Windows
- **Python Support**: 3.8, 3.9, 3.10, 3.11, 3.12, 3.13
- **FFmpeg Support**: 4.0+
- **Last Updated**: 2024

---

## 🎬 Get Started

Choose your platform and start converting videos with professional-quality results!

- **macOS**: Navigate to `MacOS/` folder and follow the setup guide
- **Windows**: Navigate to `WINDOWS/` folder and run `setup_windows.bat`

**Created with ❤️ by [Jayaram Yalla](https://www.linkedin.com/in/jayaramyalla/)**
