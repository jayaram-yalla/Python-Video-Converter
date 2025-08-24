#!/bin/bash
# GUI Launcher for Python Video Converter

echo "🚀 Launching Python Video Converter GUI..."

# Activate virtual environment
source venv/bin/activate

# Check if CustomTkinter is available
python -c "import customtkinter; print('✅ CustomTkinter available')" 2>/dev/null || {
    echo "⚠️  CustomTkinter not found, installing..."
    pip install customtkinter
}

# Launch GUI
echo "🎬 Starting GUI application..."
python src/gui_launcher.py
