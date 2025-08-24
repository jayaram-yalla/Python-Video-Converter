# FFmpeg Commands Reference - Python Video Converter

This document contains all the pure FFmpeg commands used in the Python Video Converter, extracted from the source code. These commands are based on Kap's video processing recipes and optimized for various output formats.

## Table of Contents

1. [GIF Conversion (Two-Pass with Palette)](#gif-conversion-two-pass-with-palette)
2. [MP4 Conversion (H.264)](#mp4-conversion-h264)
3. [WebM Conversion (VP9)](#webm-conversion-vp9)
4. [APNG Conversion (Animated PNG)](#apng-conversion-animated-png)
5. [HEVC Conversion (H.265)](#hevc-conversion-h265)
6. [AV1 Conversion](#av1-conversion)
7. [Common Operations](#common-operations)
8. [Gifsicle Commands](#gifsicle-commands)

---

## GIF Conversion (Two-Pass with Palette)

The GIF conversion uses a two-pass process for optimal quality and file size.

### Pass 1: Generate Palette
```bash
# Basic palette generation
ffmpeg -i input.mp4 -vf "fps=15,palettegen" palette.png

# With scaling and higher quality
ffmpeg -i input.mp4 -vf "fps=30,scale=480:-1:flags=lanczos,palettegen" palette.png

# With custom dimensions
ffmpeg -i input.mp4 -vf "fps=15,scale=640:480:flags=lanczos,palettegen" palette.png
```

### Pass 2: Convert to GIF using Palette
```bash
# Basic conversion with palette
ffmpeg -i input.mp4 -i palette.png -filter_complex "fps=15[x]; [x][1:v]paletteuse" -loop 0 output.gif

# With scaling and high quality
ffmpeg -i input.mp4 -i palette.png -filter_complex "fps=30,scale=480:-1:flags=lanczos[x]; [x][1:v]paletteuse" -loop 0 output.gif

# With custom dimensions
ffmpeg -i input.mp4 -i palette.png -filter_complex "fps=15,scale=640:480:flags=lanczos[x]; [x][1:v]paletteuse" -loop 0 output.gif

# No loop (play once)
ffmpeg -i input.mp4 -i palette.png -filter_complex "fps=15,scale=640:480:flags=lanczos[x]; [x][1:v]paletteuse" -loop -1 output.gif
```

### Single-Pass GIF (Fallback)
```bash
# Basic single-pass GIF
ffmpeg -i input.mp4 -r 15 -vf "fps=15" -loop 0 output.gif

# With scaling
ffmpeg -i input.mp4 -r 15 -vf "fps=15,scale=640:480:flags=lanczos" -loop 0 output.gif
```

### **Command Options Explained:**
- `-vf "fps=N"`: Set frame rate to N fps
- `scale=W:H:flags=lanczos`: Scale video with high-quality Lanczos filter
- `palettegen`: Generate optimal color palette for GIF
- `paletteuse`: Apply the generated palette
- `-loop 0`: Loop forever
- `-loop -1`: No loop (play once)

---

## MP4 Conversion (H.264)

High-quality H.264 encoding optimized for web streaming.

```bash
# Basic H.264 conversion
ffmpeg -i input.mov -c:v libx264 -preset medium -crf 23 -r 30 -c:a aac -b:a 128k -pix_fmt yuv420p -movflags +faststart output.mp4

# With custom frame rate and scaling
ffmpeg -i input.mov -c:v libx264 -preset medium -crf 23 -r 15 -vf "scale=1280:720" -c:a aac -b:a 128k -pix_fmt yuv420p -movflags +faststart output.mp4

# Without audio (muted)
ffmpeg -i input.mov -c:v libx264 -preset medium -crf 23 -r 30 -vf "scale=1280:720" -an -pix_fmt yuv420p -movflags +faststart output.mp4

# High quality (lower CRF)
ffmpeg -i input.mov -c:v libx264 -preset slow -crf 18 -r 30 -c:a aac -b:a 192k -pix_fmt yuv420p -movflags +faststart output.mp4

# Fast encoding (higher CRF)
ffmpeg -i input.mov -c:v libx264 -preset fast -crf 28 -r 30 -c:a aac -b:a 128k -pix_fmt yuv420p -movflags +faststart output.mp4
```

### **Command Options Explained:**
- `-c:v libx264`: Use H.264 video codec
- `-preset medium`: Encoding speed (ultrafast, fast, medium, slow, slower)
- `-crf 23`: Quality (0-51, lower = better quality, 18-28 recommended)
- `-c:a aac`: Use AAC audio codec
- `-b:a 128k`: Audio bitrate
- `-pix_fmt yuv420p`: Pixel format for compatibility
- `-movflags +faststart`: Optimize for web streaming

---

## WebM Conversion (VP9)

VP9 encoding for modern web browsers with excellent compression.

```bash
# Basic VP9 WebM conversion
ffmpeg -i input.mov -c:v libvpx-vp9 -deadline good -b:v 1M -crf 30 -r 30 -threads 8 -tile-columns 1 -tile-rows 0 -frame-parallel 1 -auto-alt-ref 1 -lag-in-frames 25 -c:a libvorbis -ac 2 -b:a 128k -strict -2 output.webm

# High quality
ffmpeg -i input.mov -c:v libvpx-vp9 -deadline best -b:v 2M -crf 25 -r 30 -threads 8 -tile-columns 1 -tile-rows 0 -frame-parallel 1 -auto-alt-ref 1 -lag-in-frames 25 -c:a libvorbis -ac 2 -b:a 192k -strict -2 output.webm

# Fast encoding
ffmpeg -i input.mov -c:v libvpx-vp9 -deadline realtime -b:v 800k -crf 35 -r 30 -threads 8 -tile-columns 2 -tile-rows 1 -frame-parallel 1 -c:a libvorbis -ac 2 -b:a 96k -strict -2 output.webm

# Without audio
ffmpeg -i input.mov -c:v libvpx-vp9 -deadline good -b:v 1M -crf 30 -r 30 -threads 8 -tile-columns 1 -tile-rows 0 -frame-parallel 1 -auto-alt-ref 1 -lag-in-frames 25 -an output.webm

# With scaling
ffmpeg -i input.mov -c:v libvpx-vp9 -deadline good -b:v 1M -crf 30 -r 30 -vf "scale=1280:720" -threads 8 -tile-columns 1 -tile-rows 0 -frame-parallel 1 -auto-alt-ref 1 -lag-in-frames 25 -c:a libvorbis -ac 2 -b:a 128k -strict -2 output.webm
```

### **Command Options Explained:**
- `-c:v libvpx-vp9`: Use VP9 video codec
- `-deadline good`: Encoding quality (best, good, realtime)
- `-b:v 1M`: Video bitrate
- `-crf 30`: Quality setting for VP9
- `-threads 8`: Number of CPU threads to use
- `-tile-columns 1 -tile-rows 0`: Tile configuration for parallel processing
- `-frame-parallel 1`: Enable frame parallel decoding
- `-auto-alt-ref 1`: Use alternate reference frames
- `-lag-in-frames 25`: Number of frames to look ahead
- `-c:a libvorbis`: Use Vorbis audio codec
- `-ac 2`: Stereo audio
- `-strict -2`: Required for experimental codecs

---

## APNG Conversion (Animated PNG)

Animated PNG with lossless compression.

```bash
# Basic APNG conversion
ffmpeg -i input.mov -vf "fps=30" -f apng -plays 0 output.apng

# With scaling
ffmpeg -i input.mov -vf "fps=15,scale=480:320:flags=lanczos" -f apng -plays 0 output.apng

# No loop (play once)
ffmpeg -i input.mov -vf "fps=30,scale=640:480:flags=lanczos" -f apng -plays 1 output.apng

# High frame rate
ffmpeg -i input.mov -vf "fps=60,scale=800:600:flags=lanczos" -f apng -plays 0 output.apng
```

### **Command Options Explained:**
- `-f apng`: Force APNG format
- `-plays 0`: Loop forever
- `-plays 1`: Play once (no loop)
- `flags=lanczos`: High-quality scaling filter

---

## HEVC Conversion (H.265)

H.265/HEVC encoding for better compression than H.264.

```bash
# Basic HEVC conversion
ffmpeg -i input.mov -c:v libx265 -preset medium -crf 28 -r 30 -tag:v hvc1 -c:a libopus -b:a 128k -pix_fmt yuv420p -movflags +faststart output.mp4

# High quality
ffmpeg -i input.mov -c:v libx265 -preset slow -crf 22 -r 30 -tag:v hvc1 -c:a libopus -b:a 192k -pix_fmt yuv420p -movflags +faststart output.mp4

# Fast encoding
ffmpeg -i input.mov -c:v libx265 -preset fast -crf 32 -r 30 -tag:v hvc1 -c:a libopus -b:a 96k -pix_fmt yuv420p -movflags +faststart output.mp4

# Without audio
ffmpeg -i input.mov -c:v libx265 -preset medium -crf 28 -r 30 -tag:v hvc1 -an -pix_fmt yuv420p -movflags +faststart output.mp4

# With scaling
ffmpeg -i input.mov -c:v libx265 -preset medium -crf 28 -r 30 -vf "scale=1920:1080" -tag:v hvc1 -c:a libopus -b:a 128k -pix_fmt yuv420p -movflags +faststart output.mp4
```

### **Command Options Explained:**
- `-c:v libx265`: Use H.265/HEVC video codec
- `-preset medium`: Encoding speed (ultrafast, fast, medium, slow, slower)
- `-crf 28`: Quality (0-51, slightly higher than H.264 due to better compression)
- `-tag:v hvc1`: Metadata tag for macOS compatibility
- `-c:a libopus`: Use Opus audio codec (high quality, low bitrate)

---

## AV1 Conversion

Next-generation AV1 encoding for maximum compression efficiency.

```bash
# Basic AV1 conversion
ffmpeg -i input.mov -c:v libaom-av1 -crf 34 -b:v 0 -r 30 -strict experimental -cpu-used 4 -row-mt 1 -tiles 2x2 -usage good -arnr-maxframes 7 -arnr-strength 5 -aq-mode 0 -c:a libopus -b:a 128k -pix_fmt yuv420p -movflags +faststart output.mp4

# High quality (slower)
ffmpeg -i input.mov -c:v libaom-av1 -crf 28 -b:v 0 -r 30 -strict experimental -cpu-used 2 -row-mt 1 -tiles 2x2 -usage good -arnr-maxframes 7 -arnr-strength 5 -aq-mode 0 -c:a libopus -b:a 192k -pix_fmt yuv420p -movflags +faststart output.mp4

# Fast encoding
ffmpeg -i input.mov -c:v libaom-av1 -crf 38 -b:v 0 -r 30 -strict experimental -cpu-used 6 -row-mt 1 -tiles 4x4 -usage good -arnr-maxframes 5 -arnr-strength 3 -aq-mode 0 -c:a libopus -b:a 96k -pix_fmt yuv420p -movflags +faststart output.mp4

# Without audio
ffmpeg -i input.mov -c:v libaom-av1 -crf 34 -b:v 0 -r 30 -strict experimental -cpu-used 4 -row-mt 1 -tiles 2x2 -usage good -arnr-maxframes 7 -arnr-strength 5 -aq-mode 0 -an -pix_fmt yuv420p -movflags +faststart output.mp4
```

### **Command Options Explained:**
- `-c:v libaom-av1`: Use AV1 video codec
- `-crf 34`: Quality setting (higher than H.264/HEVC due to better compression)
- `-b:v 0`: Variable bitrate (CRF mode)
- `-strict experimental`: AV1 may be experimental in some FFmpeg builds
- `-cpu-used 4`: Speed setting (0-8, higher = faster encoding, lower quality)
- `-row-mt 1`: Enable row-based multi-threading
- `-tiles 2x2`: Tile configuration for parallel processing
- `-usage good`: Encoding mode (good, best)
- `-arnr-maxframes 7`: Adaptive noise reduction max frames
- `-arnr-strength 5`: Noise reduction strength
- `-aq-mode 0`: Adaptive quantization mode

---

## Common Operations

### Basic Video Information
```bash
# Get video information
ffmpeg -i input.mp4 -f null -

# Get detailed probe information
ffprobe -v quiet -print_format json -show_format -show_streams input.mp4
```

### Trimming Video
```bash
# Trim from 10 seconds to 30 seconds
ffmpeg -i input.mp4 -ss 10 -to 30 -c copy output.mp4

# Trim first 10 seconds
ffmpeg -i input.mp4 -ss 10 -c copy output.mp4

# Trim to 20 seconds duration
ffmpeg -i input.mp4 -t 20 -c copy output.mp4
```

### Scaling and Cropping
```bash
# Scale to specific size
ffmpeg -i input.mp4 -vf "scale=1280:720" output.mp4

# Scale maintaining aspect ratio
ffmpeg -i input.mp4 -vf "scale=1280:-1" output.mp4

# Crop video
ffmpeg -i input.mp4 -vf "crop=640:480:100:50" output.mp4

# Scale with high-quality filter
ffmpeg -i input.mp4 -vf "scale=1280:720:flags=lanczos" output.mp4
```

### Frame Rate Operations
```bash
# Change frame rate
ffmpeg -i input.mp4 -r 30 output.mp4

# Change frame rate with interpolation
ffmpeg -i input.mp4 -vf "fps=30" output.mp4

# Slow motion (half speed)
ffmpeg -i input.mp4 -vf "setpts=2.0*PTS" output.mp4

# Speed up (double speed)
ffmpeg -i input.mp4 -vf "setpts=0.5*PTS" output.mp4
```

### Audio Operations
```bash
# Remove audio
ffmpeg -i input.mp4 -an output.mp4

# Extract audio only
ffmpeg -i input.mp4 -vn -c:a copy audio.aac

# Change audio bitrate
ffmpeg -i input.mp4 -c:v copy -c:a aac -b:a 128k output.mp4

# Normalize audio volume
ffmpeg -i input.mp4 -af "volume=1.5" output.mp4
```

---

## Gifsicle Commands

Gifsicle is used for additional GIF compression and optimization.

```bash
# Basic compression
gifsicle --batch input.gif

# Lossy compression
gifsicle --batch --lossy=50 input.gif

# Optimize with different lossy levels
gifsicle --batch --lossy=30 input.gif   # Light compression
gifsicle --batch --lossy=80 input.gif   # Heavy compression

# Optimize colors
gifsicle --batch --optimize=3 input.gif

# Reduce colors
gifsicle --batch --colors=64 input.gif

# Remove comments and optimize
gifsicle --batch --optimize=3 --no-comments input.gif

# Create optimized copy
gifsicle --optimize=3 --lossy=50 input.gif -o output.gif
```

### **Gifsicle Options Explained:**
- `--batch`: Modify file in place
- `--lossy=N`: Lossy compression level (1-200)
- `--optimize=N`: Optimization level (1-3)
- `--colors=N`: Reduce to N colors
- `--no-comments`: Remove metadata comments

---

## Quality and Size Guidelines

### File Size vs Quality Trade-offs

**H.264 (MP4):**
- CRF 18-22: Very high quality, large files
- CRF 23-28: Good quality, reasonable size
- CRF 29-34: Lower quality, smaller files

**VP9 (WebM):**
- CRF 25-30: High quality
- CRF 31-35: Good quality
- CRF 36-40: Lower quality

**HEVC (H.265):**
- CRF 22-26: Very high quality
- CRF 27-31: Good quality
- CRF 32-36: Lower quality

**AV1:**
- CRF 28-32: Very high quality
- CRF 33-37: Good quality
- CRF 38-42: Lower quality

### Recommended Settings by Use Case

**Web Streaming:**
- H.264: `-preset medium -crf 23 -movflags +faststart`
- WebM: `-deadline good -crf 30`

**Archive/Backup:**
- HEVC: `-preset slow -crf 22`
- AV1: `-cpu-used 2 -crf 28`

**Social Media:**
- H.264: `-preset fast -crf 28`
- GIF: `fps=15` with palette generation

**High Quality Animation:**
- APNG: `-vf fps=30`
- GIF: Two-pass with palette, `fps=30`

---

## Performance Tips

1. **Use hardware acceleration when available:**
   ```bash
   # NVIDIA GPU
   ffmpeg -hwaccel cuda -i input.mp4 -c:v h264_nvenc output.mp4
   
   # Intel Quick Sync
   ffmpeg -hwaccel qsv -i input.mp4 -c:v h264_qsv output.mp4
   
   # Apple VideoToolbox (macOS)
   ffmpeg -hwaccel videotoolbox -i input.mp4 -c:v h264_videotoolbox output.mp4
   ```

2. **Optimize thread usage:**
   ```bash
   # Use all CPU cores
   ffmpeg -threads 0 -i input.mp4 output.mp4
   
   # Specify thread count
   ffmpeg -threads 8 -i input.mp4 output.mp4
   ```

3. **Memory optimization for large files:**
   ```bash
   # Reduce memory usage
   ffmpeg -i input.mp4 -c:v libx264 -preset ultrafast -crf 23 output.mp4
   ```

---

This reference covers all the FFmpeg commands used in the Python Video Converter. Each command can be customized further based on specific requirements for quality, file size, and encoding speed.
