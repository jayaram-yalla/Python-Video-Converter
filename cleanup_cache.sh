#!/bin/bash
# Python Video Converter - Cache Cleanup Script
# Created by Jayaram Yalla (https://www.linkedin.com/in/jayaramyalla/)
#
# This script removes Python cache files and directories from the project

echo "🧹 Cleaning up Python cache files..."

# Remove __pycache__ directories from source code
echo "Removing __pycache__ directories from source code..."
find ./MacOS/src ./WINDOWS/src -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

# Remove .pyc files
echo "Removing .pyc files..."
find ./MacOS/src ./WINDOWS/src -name "*.pyc" -delete 2>/dev/null || true

# Remove .pyo files
echo "Removing .pyo files..."
find ./MacOS/src ./WINDOWS/src -name "*.pyo" -delete 2>/dev/null || true

# Remove .pyd files (Windows)
echo "Removing .pyd files..."
find ./MacOS/src ./WINDOWS/src -name "*.pyd" -delete 2>/dev/null || true

# Remove temporary files
echo "Removing temporary video files..."
find . -maxdepth 2 -name "*.tmp" -delete 2>/dev/null || true
find . -maxdepth 2 -name "*.converting" -delete 2>/dev/null || true
find . -maxdepth 2 -name "palette_*.png" -delete 2>/dev/null || true

echo "✅ Cache cleanup completed!"
echo ""
echo "📋 Summary:"
echo "   - Removed __pycache__ directories from source code"
echo "   - Removed .pyc, .pyo, .pyd files"
echo "   - Removed temporary conversion files"
echo ""
echo "💡 Note: Virtual environment cache files are preserved"
