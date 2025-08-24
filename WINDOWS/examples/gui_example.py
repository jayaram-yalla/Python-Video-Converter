"""Example of using the GUI programmatically and customization examples."""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def launch_gui():
    """Simple example of launching the GUI."""
    try:
        from src.gui.main_window import VideoConverterGUI
        
        print("🚀 Launching Python Video Converter GUI...")
        app = VideoConverterGUI()
        app.run()
        
    except ImportError as e:
        print(f"❌ GUI dependencies not available: {e}")
        print("Install with: pip install customtkinter")
        return False
    
    return True


def launch_gui_with_presets():
    """Example of launching GUI with preset values."""
    try:
        from src.gui.main_window import VideoConverterGUI
        
        # Create GUI instance
        app = VideoConverterGUI()
        
        # Set some default values
        app.format_var.set("gif")
        app.fps_var.set("20")
        app.width_var.set("480")
        app.loop_var.set(True)
        
        # Pre-fill input file if it exists
        sample_files = ["sample.mp4", "test.mov", "demo.avi"]
        for sample_file in sample_files:
            if os.path.exists(sample_file):
                app.input_file_var.set(sample_file)
                app.auto_generate_output_filename()
                break
        
        print("🚀 Launching GUI with GIF presets...")
        app.run()
        
    except ImportError as e:
        print(f"❌ GUI dependencies not available: {e}")
        print("Install with: pip install customtkinter")
        return False
    
    return True


class CustomVideoConverterGUI:
    """Example of extending the GUI with custom features."""
    
    def __init__(self):
        try:
            from src.gui.main_window import VideoConverterGUI
            self.gui = VideoConverterGUI()
            self.add_custom_features()
        except ImportError:
            raise ImportError("GUI dependencies not available. Install with: pip install customtkinter")
    
    def add_custom_features(self):
        """Add custom features to the GUI."""
        # Add custom presets
        self.add_preset_buttons()
        
        # Add batch conversion capability
        self.add_batch_conversion()
    
    def add_preset_buttons(self):
        """Add preset buttons for common conversions."""
        try:
            import tkinter as tk
            from tkinter import ttk
            
            # Create preset frame
            preset_frame = ttk.LabelFrame(self.gui.root, text="Quick Presets")
            preset_frame.grid(row=4, column=0, sticky="ew", padx=10, pady=5)
            
            # Preset buttons
            presets = [
                ("🎞️ Social Media GIF", self.preset_social_gif),
                ("📱 Mobile MP4", self.preset_mobile_mp4),
                ("💻 Web WebM", self.preset_web_webm),
                ("🔥 High Quality HEVC", self.preset_hq_hevc)
            ]
            
            for i, (text, command) in enumerate(presets):
                btn = ttk.Button(preset_frame, text=text, command=command)
                btn.grid(row=0, column=i, padx=5, pady=5)
                
        except Exception as e:
            print(f"Could not add preset buttons: {e}")
    
    def preset_social_gif(self):
        """Preset for social media GIF."""
        self.gui.format_var.set("gif")
        self.gui.fps_var.set("15")
        self.gui.width_var.set("480")
        self.gui.height_var.set("")
        self.gui.loop_var.set(True)
        self.gui.lossy_var.set(True)
        self.gui.auto_generate_output_filename()
        print("📱 Applied Social Media GIF preset")
    
    def preset_mobile_mp4(self):
        """Preset for mobile MP4."""
        self.gui.format_var.set("mp4")
        self.gui.fps_var.set("30")
        self.gui.width_var.set("720")
        self.gui.height_var.set("1280")  # Portrait for mobile
        self.gui.loop_var.set(False)
        self.gui.mute_var.set(False)
        self.gui.auto_generate_output_filename()
        print("📱 Applied Mobile MP4 preset")
    
    def preset_web_webm(self):
        """Preset for web WebM."""
        self.gui.format_var.set("webm")
        self.gui.fps_var.set("30")
        self.gui.width_var.set("1280")
        self.gui.height_var.set("720")
        self.gui.loop_var.set(False)
        self.gui.mute_var.set(False)
        self.gui.auto_generate_output_filename()
        print("💻 Applied Web WebM preset")
    
    def preset_hq_hevc(self):
        """Preset for high quality HEVC."""
        self.gui.format_var.set("hevc")
        self.gui.fps_var.set("60")
        self.gui.width_var.set("1920")
        self.gui.height_var.set("1080")
        self.gui.loop_var.set(False)
        self.gui.mute_var.set(False)
        self.gui.auto_generate_output_filename()
        print("🔥 Applied High Quality HEVC preset")
    
    def add_batch_conversion(self):
        """Add batch conversion capability."""
        try:
            import tkinter as tk
            from tkinter import ttk, filedialog
            
            # Create batch frame
            batch_frame = ttk.LabelFrame(self.gui.root, text="Batch Conversion")
            batch_frame.grid(row=5, column=0, sticky="ew", padx=10, pady=5)
            
            # Batch buttons
            ttk.Button(
                batch_frame, 
                text="📁 Select Multiple Files", 
                command=self.select_batch_files
            ).pack(side="left", padx=5, pady=5)
            
            ttk.Button(
                batch_frame, 
                text="🚀 Convert All", 
                command=self.convert_batch_files
            ).pack(side="left", padx=5, pady=5)
            
            # File list
            self.batch_files = []
            
        except Exception as e:
            print(f"Could not add batch conversion: {e}")
    
    def select_batch_files(self):
        """Select multiple files for batch conversion."""
        try:
            from tkinter import filedialog
            
            filetypes = [
                ("Video files", "*.mp4 *.mov *.avi *.mkv *.webm *.flv *.wmv"),
                ("All files", "*.*")
            ]
            
            files = filedialog.askopenfilenames(
                title="Select Videos for Batch Conversion",
                filetypes=filetypes
            )
            
            self.batch_files = list(files)
            print(f"📁 Selected {len(self.batch_files)} files for batch conversion")
            
        except Exception as e:
            print(f"Error selecting batch files: {e}")
    
    def convert_batch_files(self):
        """Convert all selected files."""
        if not self.batch_files:
            print("⚠️ No files selected for batch conversion")
            return
        
        try:
            import threading
            from src.video_converter import VideoConverter
            from src.video_types import Format
            
            converter = VideoConverter()
            format_enum = Format(self.gui.format_var.get().lower())
            
            def batch_convert():
                for i, input_file in enumerate(self.batch_files):
                    print(f"🔄 Converting {i+1}/{len(self.batch_files)}: {Path(input_file).name}")
                    
                    try:
                        # Generate output path
                        output_path = converter.get_converter(format_enum).get_output_path(
                            input_file, 
                            str(Path(input_file).parent)
                        )
                        
                        # Convert
                        converter.convert(
                            input_path=input_file,
                            output_path=output_path,
                            format_type=format_enum,
                            fps=int(self.gui.fps_var.get() or 30),
                            width=int(self.gui.width_var.get()) if self.gui.width_var.get() else None,
                            height=int(self.gui.height_var.get()) if self.gui.height_var.get() else None,
                            should_crop=bool(self.gui.width_var.get() or self.gui.height_var.get()),
                            should_mute=self.gui.mute_var.get(),
                            should_loop=self.gui.loop_var.get(),
                            lossy_compression=self.gui.lossy_var.get()
                        )
                        
                        print(f"✅ Completed: {Path(output_path).name}")
                        
                    except Exception as e:
                        print(f"❌ Error converting {Path(input_file).name}: {e}")
                
                print("🎉 Batch conversion completed!")
            
            # Run in background thread
            thread = threading.Thread(target=batch_convert, daemon=True)
            thread.start()
            
        except Exception as e:
            print(f"Error in batch conversion: {e}")
    
    def run(self):
        """Run the custom GUI."""
        self.gui.run()


def main():
    """Main function to demonstrate GUI examples."""
    print("🎬 Python Video Converter - GUI Examples")
    print("=" * 50)
    
    choice = input("""
Choose an option:
1. Launch basic GUI
2. Launch GUI with presets
3. Launch custom GUI with extra features
4. Exit

Enter choice (1-4): """).strip()
    
    if choice == "1":
        print("\n🚀 Launching basic GUI...")
        launch_gui()
    
    elif choice == "2":
        print("\n🚀 Launching GUI with GIF presets...")
        launch_gui_with_presets()
    
    elif choice == "3":
        print("\n🚀 Launching custom GUI with extra features...")
        try:
            custom_gui = CustomVideoConverterGUI()
            custom_gui.run()
        except ImportError as e:
            print(f"❌ Error: {e}")
    
    elif choice == "4":
        print("👋 Goodbye!")
    
    else:
        print("❌ Invalid choice")


if __name__ == "__main__":
    main()
