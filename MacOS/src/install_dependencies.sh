#!/bin/bash
# FFmpeg and Gifsicle installer for macOS

echo "🍎 Installing dependencies on macOS..."

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "📦 Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# Install FFmpeg
echo "🎬 Installing FFmpeg..."
brew install ffmpeg

# Install Gifsicle
echo "🖼️  Installing Gifsicle..."
brew install gifsicle

echo "✅ Installation complete!"
echo "🚀 You can now run the Python Video Converter"
