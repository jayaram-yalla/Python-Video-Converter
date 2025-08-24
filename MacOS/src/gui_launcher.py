"""GUI launcher for Python Video Converter."""

import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def setup_bundled_binaries():
    """Set up PATH to include bundled binaries when running as app bundle."""
    # Check if we're running from an app bundle
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # PyInstaller bundle - add bundled binaries to PATH
        bundle_bin_path = os.path.join(sys._MEIPASS, 'bin')
        if os.path.exists(bundle_bin_path):
            current_path = os.environ.get('PATH', '')
            os.environ['PATH'] = f"{bundle_bin_path}:{current_path}"
            print(f"✅ Added bundled binaries to PATH: {bundle_bin_path}")
            return True
    
    # Also check for macOS app bundle structure
    script_dir = os.path.dirname(os.path.abspath(__file__))
    possible_paths = [
        # When running from within app bundle
        os.path.join(script_dir, '..', 'Resources', 'bin'),
        os.path.join(script_dir, '..', '..', 'Resources', 'bin'),
        os.path.join(script_dir, '..', '..', '..', 'Resources', 'bin'),
    ]
    
    for bin_path in possible_paths:
        bin_path = os.path.abspath(bin_path)
        if os.path.exists(bin_path) and os.path.exists(os.path.join(bin_path, 'ffmpeg')):
            current_path = os.environ.get('PATH', '')
            os.environ['PATH'] = f"{bin_path}:{current_path}"
            print(f"✅ Added bundled binaries to PATH: {bin_path}")
            return True
    
    print("⚠️  Could not find bundled binaries, using system PATH")
    return False

try:
    # Set up bundled binaries first
    setup_bundled_binaries()
    
    from src.gui.main_window import VideoConverterGUI
    from src.utils.system_check import check_system_dependencies
    
    def main():
        """Launch the GUI application."""
        print("🚀 Starting Python Video Converter GUI...")
        
        # Check system dependencies
        print("🔍 Checking system dependencies...")
        dependencies_ok = check_system_dependencies(auto_install=False)
        
        if not dependencies_ok:
            print("\n❌ Some dependencies are missing!")
            
            # Ask user what to do
            while True:
                choice = input("""
Choose an option:
1. Try to auto-install dependencies
2. Continue anyway (may not work properly)
3. Exit and install manually

Enter choice (1-3): """).strip()
                
                if choice == "1":
                    print("📦 Attempting to install dependencies...")
                    if check_system_dependencies(auto_install=True):
                        print("✅ Dependencies installed successfully!")
                        break
                    else:
                        print("❌ Auto-installation failed. Try manual installation.")
                        continue
                        
                elif choice == "2":
                    print("⚠️  Continuing with missing dependencies...")
                    break
                    
                elif choice == "3":
                    print("👋 Goodbye! Install dependencies and try again.")
                    return
                    
                else:
                    print("❌ Invalid choice. Please enter 1, 2, or 3.")
        else:
            print("✅ All dependencies available!")
        
        # Launch GUI
        print("🖥️  Launching GUI...")
        app = VideoConverterGUI()
        app.run()
    
    if __name__ == "__main__":
        main()
        
except ImportError as e:
    print(f"❌ Error importing GUI components: {e}")
    print("\n💡 To use the GUI, install additional dependencies:")
    print("   pip install customtkinter")
    print("\nOr use the command-line interface instead:")
    print("   python -m src.cli --help")
    sys.exit(1)
