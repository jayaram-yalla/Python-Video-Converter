"""Main GUI window for Python Video Converter.

Created by Jayaram Yalla
LinkedIn: https://www.linkedin.com/in/jayaramyalla/
"""

import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from typing import Optional, Callable

try:
    import customtkinter as ctk
    CTK_AVAILABLE = True
except ImportError:
    CTK_AVAILABLE = False

from ..video_converter import VideoConverter
from ..video_types import Format
from ..utils.ffmpeg_utils import get_video_info


class VideoConverterGUI:
    """Main GUI application for video conversion."""
    
    def __init__(self):
        # Initialize converter
        self.converter = VideoConverter()
        self.current_conversion_thread: Optional[threading.Thread] = None
        self.conversion_cancelled = False
        
        # Setup main window
        if CTK_AVAILABLE:
            ctk.set_appearance_mode("system")  # "system", "dark", "light"
            ctk.set_default_color_theme("blue")  # "blue", "green", "dark-blue"
            self.root = ctk.CTk()
        else:
            self.root = tk.Tk()
        
        self.root.title("Python Video Converter - Created by Jayaram Yalla")
        self.root.geometry("800x600")
        self.root.minsize(700, 500)
        
        # Variables
        self.input_file_var = tk.StringVar()
        self.output_file_var = tk.StringVar()
        self.format_var = tk.StringVar(value="gif")
        self.fps_var = tk.StringVar(value="30")
        self.width_var = tk.StringVar()
        self.height_var = tk.StringVar()
        self.start_time_var = tk.StringVar(value="0")
        self.end_time_var = tk.StringVar()
        self.mute_var = tk.BooleanVar()
        self.loop_var = tk.BooleanVar(value=True)
        self.lossy_var = tk.BooleanVar()
        
        # Progress variables
        self.progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Ready")
        self.eta_var = tk.StringVar()
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface."""
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        
        # Header
        self.create_header()
        
        # Main content area
        self.create_main_area()
        
        # Progress area
        self.create_progress_area()
        
        # Status bar
        self.create_status_bar()
        
        # Attribution footer
        self.create_attribution_footer()
    
    def create_header(self):
        """Create the header section."""
        if CTK_AVAILABLE:
            header_frame = ctk.CTkFrame(self.root)
        else:
            header_frame = ttk.Frame(self.root)
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        header_frame.columnconfigure(1, weight=1)
        
        # Title
        if CTK_AVAILABLE:
            title_label = ctk.CTkLabel(
                header_frame, 
                text="🎬 Python Video Converter",
                font=ctk.CTkFont(size=20, weight="bold")
            )
        else:
            title_label = ttk.Label(
                header_frame,
                text="🎬 Python Video Converter",
                font=("Arial", 16, "bold")
            )
        title_label.grid(row=0, column=0, sticky="w", padx=10, pady=10)
        
        # Subtitle
        if CTK_AVAILABLE:
            subtitle_label = ctk.CTkLabel(
                header_frame,
                text="Convert videos to GIF, MP4, WebM, APNG, HEVC, and AV1",
                font=ctk.CTkFont(size=12)
            )
        else:
            subtitle_label = ttk.Label(
                header_frame,
                text="Convert videos to GIF, MP4, WebM, APNG, HEVC, and AV1"
            )
        subtitle_label.grid(row=1, column=0, sticky="w", padx=10, pady=(0, 10))
    
    def create_main_area(self):
        """Create the main content area."""
        if CTK_AVAILABLE:
            main_frame = ctk.CTkFrame(self.root)
        else:
            main_frame = ttk.Frame(self.root)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        main_frame.columnconfigure(1, weight=1)
        
        # File selection section
        self.create_file_section(main_frame, 0)
        
        # Conversion options section
        self.create_options_section(main_frame, 1)
        
        # Advanced options section
        self.create_advanced_section(main_frame, 2)
        
        # Action buttons
        self.create_action_buttons(main_frame, 3)
    
    def create_file_section(self, parent, row):
        """Create file selection section."""
        # Input file/folder
        if CTK_AVAILABLE:
            ttk.Label(parent, text="Input:").grid(row=row, column=0, sticky="w", padx=5, pady=5)
            input_frame = ctk.CTkFrame(parent)
        else:
            ttk.Label(parent, text="Input:").grid(row=row, column=0, sticky="w", padx=5, pady=5)
            input_frame = ttk.Frame(parent)
        input_frame.grid(row=row, column=1, sticky="ew", padx=5, pady=5)
        input_frame.columnconfigure(0, weight=1)
        
        if CTK_AVAILABLE:
            self.input_entry = ctk.CTkEntry(input_frame, textvariable=self.input_file_var)
            file_btn = ctk.CTkButton(input_frame, text="📄 File", command=self.browse_input_file, width=60)
            folder_btn = ctk.CTkButton(input_frame, text="📁 Folder", command=self.browse_input_folder, width=60)
        else:
            self.input_entry = ttk.Entry(input_frame, textvariable=self.input_file_var)
            file_btn = ttk.Button(input_frame, text="📄 File", command=self.browse_input_file)
            folder_btn = ttk.Button(input_frame, text="📁 Folder", command=self.browse_input_folder)
        
        self.input_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        file_btn.grid(row=0, column=1, padx=(0, 2))
        folder_btn.grid(row=0, column=2)
        
        # Batch options (shown when folder is selected)
        row += 1
        if CTK_AVAILABLE:
            ttk.Label(parent, text="Batch Options:").grid(row=row, column=0, sticky="w", padx=5, pady=2)
            batch_frame = ctk.CTkFrame(parent)
        else:
            ttk.Label(parent, text="Batch Options:").grid(row=row, column=0, sticky="w", padx=5, pady=2)
            batch_frame = ttk.Frame(parent)
        batch_frame.grid(row=row, column=1, sticky="ew", padx=5, pady=2)
        
        # Initialize batch variables
        self.recursive_var = tk.BooleanVar(value=True)
        self.preserve_structure_var = tk.BooleanVar(value=True)
        self.overwrite_var = tk.BooleanVar()
        self.is_batch_mode = tk.BooleanVar()
        
        ttk.Checkbutton(batch_frame, text="Recursive", variable=self.recursive_var).pack(side="left", padx=(0, 10))
        ttk.Checkbutton(batch_frame, text="Preserve Structure", variable=self.preserve_structure_var).pack(side="left", padx=(0, 10))
        ttk.Checkbutton(batch_frame, text="Overwrite Existing", variable=self.overwrite_var).pack(side="left")
        
        # Output file
        row += 1
        if CTK_AVAILABLE:
            ttk.Label(parent, text="Output File:").grid(row=row, column=0, sticky="w", padx=5, pady=5)
            output_frame = ctk.CTkFrame(parent)
        else:
            ttk.Label(parent, text="Output File:").grid(row=row, column=0, sticky="w", padx=5, pady=5)
            output_frame = ttk.Frame(parent)
        output_frame.grid(row=row, column=1, sticky="ew", padx=5, pady=5)
        output_frame.columnconfigure(0, weight=1)
        
        if CTK_AVAILABLE:
            self.output_entry = ctk.CTkEntry(output_frame, textvariable=self.output_file_var)
            save_btn = ctk.CTkButton(output_frame, text="Save As...", command=self.browse_output_file, width=80)
        else:
            self.output_entry = ttk.Entry(output_frame, textvariable=self.output_file_var)
            save_btn = ttk.Button(output_frame, text="Save As...", command=self.browse_output_file)
        
        self.output_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        save_btn.grid(row=0, column=1)
    
    def create_options_section(self, parent, row):
        """Create conversion options section."""
        if CTK_AVAILABLE:
            options_frame = ctk.CTkFrame(parent)
        else:
            options_frame = ttk.LabelFrame(parent, text="Conversion Options")
        options_frame.grid(row=row, column=0, columnspan=2, sticky="ew", padx=5, pady=10)
        options_frame.columnconfigure(1, weight=1)
        options_frame.columnconfigure(3, weight=1)
        
        # Format selection
        ttk.Label(options_frame, text="Format:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        if CTK_AVAILABLE:
            format_combo = ctk.CTkComboBox(
                options_frame, 
                values=[f.value.upper() for f in Format],
                variable=self.format_var,
                command=self.on_format_changed
            )
        else:
            format_combo = ttk.Combobox(
                options_frame,
                values=[f.value.upper() for f in Format],
                textvariable=self.format_var,
                state="readonly"
            )
            format_combo.bind("<<ComboboxSelected>>", self.on_format_changed)
        format_combo.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        
        # FPS with dropdown presets
        ttk.Label(options_frame, text="FPS:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        
        # Common FPS values
        fps_values = ["10", "12", "15", "20", "24", "25", "30", "48", "50", "60", "120"]
        if CTK_AVAILABLE:
            self.fps_combo = ctk.CTkComboBox(
                options_frame, 
                values=fps_values,
                variable=self.fps_var,
                width=80
            )
        else:
            self.fps_combo = ttk.Combobox(
                options_frame,
                values=fps_values,
                textvariable=self.fps_var,
                width=8
            )
        self.fps_combo.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        
        # Dimensions with dropdown presets
        ttk.Label(options_frame, text="Width:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        
        # Common width values
        width_values = ["", "320", "480", "640", "720", "854", "1280", "1920", "2560", "3840"]
        if CTK_AVAILABLE:
            self.width_combo = ctk.CTkComboBox(
                options_frame, 
                values=width_values,
                variable=self.width_var,
                width=100
            )
        else:
            self.width_combo = ttk.Combobox(
                options_frame,
                values=width_values,
                textvariable=self.width_var,
                width=8
            )
        self.width_combo.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        
        ttk.Label(options_frame, text="Height:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        
        # Common height values
        height_values = ["", "240", "320", "360", "480", "576", "720", "1080", "1440", "2160"]
        if CTK_AVAILABLE:
            self.height_combo = ctk.CTkComboBox(
                options_frame, 
                values=height_values,
                variable=self.height_var,
                width=100
            )
        else:
            self.height_combo = ttk.Combobox(
                options_frame,
                values=height_values,
                textvariable=self.height_var,
                width=8
            )
        self.height_combo.grid(row=1, column=3, sticky="w", padx=5, pady=5)
        
        # Add resolution preset buttons
        preset_frame = ttk.Frame(options_frame)
        preset_frame.grid(row=2, column=0, columnspan=4, sticky="ew", padx=5, pady=5)
        
        ttk.Label(preset_frame, text="Quick Presets:").pack(side="left", padx=(0, 5))
        
        presets = [
            ("480p", "854", "480"),
            ("720p", "1280", "720"),
            ("1080p", "1920", "1080"),
            ("4K", "3840", "2160"),
            ("Square", "720", "720"),
            ("Portrait", "720", "1280")
        ]
        
        for name, width, height in presets:
            if CTK_AVAILABLE:
                btn = ctk.CTkButton(
                    preset_frame, 
                    text=name, 
                    command=lambda w=width, h=height: self.set_resolution_preset(w, h),
                    width=60,
                    height=25
                )
            else:
                btn = ttk.Button(
                    preset_frame, 
                    text=name, 
                    command=lambda w=width, h=height: self.set_resolution_preset(w, h)
                )
            btn.pack(side="left", padx=2)
        
        # Add auto-detect button
        if CTK_AVAILABLE:
            auto_btn = ctk.CTkButton(
                preset_frame, 
                text="📹 Auto-Detect", 
                command=self.auto_detect_resolution,
                width=80,
                height=25
            )
        else:
            auto_btn = ttk.Button(
                preset_frame, 
                text="📹 Auto-Detect", 
                command=self.auto_detect_resolution
            )
        auto_btn.pack(side="left", padx=5)
        
        # Add clear button
        if CTK_AVAILABLE:
            clear_btn = ctk.CTkButton(
                preset_frame, 
                text="🗑️ Clear", 
                command=self.clear_resolution,
                width=60,
                height=25
            )
        else:
            clear_btn = ttk.Button(
                preset_frame, 
                text="🗑️ Clear", 
                command=self.clear_resolution
            )
        clear_btn.pack(side="left", padx=2)
    
    def create_advanced_section(self, parent, row):
        """Create advanced options section."""
        if CTK_AVAILABLE:
            advanced_frame = ctk.CTkFrame(parent)
        else:
            advanced_frame = ttk.LabelFrame(parent, text="Advanced Options")
        advanced_frame.grid(row=row, column=0, columnspan=2, sticky="ew", padx=5, pady=10)
        advanced_frame.columnconfigure(1, weight=1)
        advanced_frame.columnconfigure(3, weight=1)
        
        # Timing
        ttk.Label(advanced_frame, text="Start Time (s):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        if CTK_AVAILABLE:
            start_entry = ctk.CTkEntry(advanced_frame, textvariable=self.start_time_var, width=80)
        else:
            start_entry = ttk.Entry(advanced_frame, textvariable=self.start_time_var, width=10)
        start_entry.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        
        ttk.Label(advanced_frame, text="End Time (s):").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        if CTK_AVAILABLE:
            end_entry = ctk.CTkEntry(advanced_frame, textvariable=self.end_time_var, width=80)
        else:
            end_entry = ttk.Entry(advanced_frame, textvariable=self.end_time_var, width=10)
        end_entry.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        
        # Checkboxes
        if CTK_AVAILABLE:
            mute_check = ctk.CTkCheckBox(advanced_frame, text="Mute Audio", variable=self.mute_var)
            loop_check = ctk.CTkCheckBox(advanced_frame, text="Loop (GIF/APNG)", variable=self.loop_var)
            lossy_check = ctk.CTkCheckBox(advanced_frame, text="Lossy Compression", variable=self.lossy_var)
        else:
            mute_check = ttk.Checkbutton(advanced_frame, text="Mute Audio", variable=self.mute_var)
            loop_check = ttk.Checkbutton(advanced_frame, text="Loop (GIF/APNG)", variable=self.loop_var)
            lossy_check = ttk.Checkbutton(advanced_frame, text="Lossy Compression", variable=self.lossy_var)
        
        mute_check.grid(row=1, column=0, sticky="w", padx=5, pady=5)
        loop_check.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        lossy_check.grid(row=1, column=2, sticky="w", padx=5, pady=5)
    
    def create_action_buttons(self, parent, row):
        """Create action buttons."""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        if CTK_AVAILABLE:
            self.convert_btn = ctk.CTkButton(
                button_frame, 
                text="🚀 Convert Video", 
                command=self.start_conversion,
                width=120,
                height=35
            )
            self.cancel_btn = ctk.CTkButton(
                button_frame, 
                text="❌ Cancel", 
                command=self.cancel_conversion,
                width=100,
                height=35,
                state="disabled"
            )
            info_btn = ctk.CTkButton(
                button_frame, 
                text="ℹ️ Video Info", 
                command=self.show_video_info,
                width=100,
                height=35
            )
        else:
            self.convert_btn = ttk.Button(
                button_frame, 
                text="🚀 Convert Video", 
                command=self.start_conversion
            )
            self.cancel_btn = ttk.Button(
                button_frame, 
                text="❌ Cancel", 
                command=self.cancel_conversion,
                state="disabled"
            )
            info_btn = ttk.Button(
                button_frame, 
                text="ℹ️ Video Info", 
                command=self.show_video_info
            )
        
        self.convert_btn.pack(side="left", padx=5)
        self.cancel_btn.pack(side="left", padx=5)
        info_btn.pack(side="left", padx=5)
    
    def create_progress_area(self, parent=None):
        """Create progress tracking area."""
        if parent is None:
            parent = self.root
            
        if CTK_AVAILABLE:
            progress_frame = ctk.CTkFrame(parent)
        else:
            progress_frame = ttk.Frame(parent)
        progress_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        progress_frame.columnconfigure(0, weight=1)
        
        # Progress bar
        if CTK_AVAILABLE:
            self.progress_bar = ctk.CTkProgressBar(progress_frame)
        else:
            self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var)
        self.progress_bar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        # Status and ETA labels
        status_frame = ttk.Frame(progress_frame)
        status_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        status_frame.columnconfigure(0, weight=1)
        
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var)
        self.status_label.grid(row=0, column=0, sticky="w")
        
        self.eta_label = ttk.Label(status_frame, textvariable=self.eta_var)
        self.eta_label.grid(row=0, column=1, sticky="e")
    
    def create_status_bar(self):
        """Create status bar."""
        status_frame = ttk.Frame(self.root)
        status_frame.grid(row=3, column=0, sticky="ew")
        status_frame.columnconfigure(1, weight=1)
        
        ttk.Label(status_frame, text="Ready").pack(side="left", padx=5)
    
    def browse_input_file(self):
        """Browse for input file."""
        filetypes = [
            ("Video files", "*.mp4 *.mov *.avi *.mkv *.webm *.flv *.wmv"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Select Input Video File",
            filetypes=filetypes
        )
        
        if filename:
            self.input_file_var.set(filename)
            self.is_batch_mode.set(False)
            # Auto-generate output filename
            self.auto_generate_output_filename()
    
    def browse_input_folder(self):
        """Browse for input folder."""
        foldername = filedialog.askdirectory(
            title="Select Folder Containing Video Files"
        )
        
        if foldername:
            self.input_file_var.set(foldername)
            self.is_batch_mode.set(True)
            # Auto-generate output folder
            self.auto_generate_output_folder()
    
    def browse_output_file(self):
        """Browse for output file."""
        format_val = self.format_var.get().lower()
        
        filetypes = [
            (f"{format_val.upper()} files", f"*.{format_val}"),
            ("All files", "*.*")
        ]
        
        # Get extension for current format
        ext = self.converter.get_output_extension(Format(format_val))
        
        filename = filedialog.asksaveasfilename(
            title="Save Converted Video As",
            defaultextension=f".{ext}",
            filetypes=filetypes
        )
        
        if filename:
            self.output_file_var.set(filename)
    
    def auto_generate_output_filename(self):
        """Auto-generate output filename based on input and format."""
        input_file = self.input_file_var.get()
        if not input_file:
            return
        
        if self.is_batch_mode.get():
            self.auto_generate_output_folder()
            return
        
        format_val = self.format_var.get().lower()
        try:
            format_enum = Format(format_val)
            ext = self.converter.get_output_extension(format_enum)
            
            input_path = Path(input_file)
            output_path = input_path.parent / f"{input_path.stem}_converted.{ext}"
            self.output_file_var.set(str(output_path))
        except ValueError:
            pass
    
    def auto_generate_output_folder(self):
        """Auto-generate output folder based on input folder and format."""
        input_path = self.input_file_var.get()
        if not input_path:
            return
        
        format_val = self.format_var.get().lower()
        input_path = Path(input_path)
        
        if input_path.is_dir():
            output_folder = input_path.parent / f"{input_path.name}_converted_{format_val}"
        else:
            output_folder = input_path.parent / f"converted_{format_val}"
        
        self.output_file_var.set(str(output_folder))
    
    def on_format_changed(self, event=None):
        """Handle format selection change."""
        self.auto_generate_output_filename()
        
        # Update FPS default based on format
        format_val = self.format_var.get().lower()
        if format_val == "gif":
            self.fps_var.set("15")
        else:
            self.fps_var.set("30")
    
    def set_resolution_preset(self, width: str, height: str):
        """Set width and height from preset button."""
        self.width_var.set(width)
        self.height_var.set(height)
        print(f"📐 Resolution preset applied: {width}x{height}")
    
    def auto_detect_resolution(self):
        """Auto-detect resolution from input video."""
        input_file = self.input_file_var.get()
        if not input_file or not os.path.exists(input_file):
            messagebox.showerror("Error", "Please select a valid input file first.")
            return
        
        try:
            from ..utils.ffmpeg_utils import get_video_info
            video_info = get_video_info(input_file)
            
            # Set the detected resolution
            self.width_var.set(str(video_info.width))
            self.height_var.set(str(video_info.height))
            
            print(f"📹 Auto-detected resolution: {video_info.width}x{video_info.height}")
            
            # Show info to user
            messagebox.showinfo(
                "Resolution Detected", 
                f"📹 Detected resolution from video:\n\n"
                f"Width: {video_info.width}px\n"
                f"Height: {video_info.height}px\n"
                f"Aspect Ratio: {video_info.width/video_info.height:.2f}:1"
            )
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to detect resolution: {e}")
    
    def clear_resolution(self):
        """Clear width and height fields."""
        self.width_var.set("")
        self.height_var.set("")
        print("🗑️ Resolution fields cleared")
    
    def show_video_info(self):
        """Show video information dialog."""
        input_file = self.input_file_var.get()
        if not input_file or not os.path.exists(input_file):
            messagebox.showerror("Error", "Please select a valid input file first.")
            return
        
        try:
            video_info = get_video_info(input_file)
            
            info_text = f"""📹 Video Information
            
📐 Dimensions: {video_info.width} x {video_info.height}
⏱️ Duration: {video_info.duration:.2f} seconds
🎞️ FPS: {video_info.fps:.2f}
🎥 Encoding: {video_info.encoding or 'Unknown'}
🔊 Has Audio: {'Yes' if video_info.has_audio else 'No'}
📁 File Size: {os.path.getsize(input_file) / (1024*1024):.2f} MB
            """
            
            messagebox.showinfo("Video Information", info_text)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to get video info: {e}")
    
    def progress_callback(self, action: str, progress: float, estimate: str = None):
        """Progress callback for conversion."""
        # Update UI in main thread
        self.root.after(0, self._update_progress, action, progress, estimate)
    
    def _update_progress(self, action: str, progress: float, estimate: str = None):
        """Update progress UI (called in main thread)."""
        self.status_var.set(f"{action}: {progress*100:.1f}%")
        
        if CTK_AVAILABLE:
            self.progress_bar.set(progress)
        else:
            self.progress_var.set(progress * 100)
        
        if estimate:
            self.eta_var.set(f"ETA: {estimate}")
        else:
            self.eta_var.set("")
        
        if progress >= 1.0:
            self.status_var.set("✅ Conversion completed!")
            self.eta_var.set("")
            self._conversion_finished()
    
    def start_conversion(self):
        """Start video conversion in background thread."""
        # Validate inputs
        if not self.input_file_var.get():
            messagebox.showerror("Error", "Please select an input file or folder.")
            return
        
        if not self.output_file_var.get():
            messagebox.showerror("Error", "Please specify an output file or folder.")
            return
        
        if not os.path.exists(self.input_file_var.get()):
            messagebox.showerror("Error", "Input file or folder does not exist.")
            return
        
        # Check if batch processing
        if self.is_batch_mode.get() or os.path.isdir(self.input_file_var.get()):
            self.start_batch_conversion()
            return
        
        # Single file conversion
        self.start_single_conversion()
    
    def start_single_conversion(self):
        """Start single file conversion."""
        # Prepare conversion parameters
        try:
            format_enum = Format(self.format_var.get().lower())
            fps = int(self.fps_var.get()) if self.fps_var.get() else 30
            width = int(self.width_var.get()) if self.width_var.get() else None
            height = int(self.height_var.get()) if self.height_var.get() else None
            start_time = float(self.start_time_var.get()) if self.start_time_var.get() else 0
            end_time = float(self.end_time_var.get()) if self.end_time_var.get() else None
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid parameter: {e}")
            return
        
        # Update UI state
        self.convert_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.conversion_cancelled = False
        self.status_var.set("Starting conversion...")
        self.eta_var.set("")
        
        # Start conversion in background thread
        self.current_conversion_thread = threading.Thread(
            target=self._run_single_conversion,
            args=(format_enum, fps, width, height, start_time, end_time),
            daemon=True
        )
        self.current_conversion_thread.start()
    
    def start_batch_conversion(self):
        """Start batch conversion of multiple files."""
        from ..utils.batch_processor import BatchProcessor
        
        # Prepare conversion parameters
        try:
            format_enum = Format(self.format_var.get().lower())
            fps = int(self.fps_var.get()) if self.fps_var.get() else 30
            width = int(self.width_var.get()) if self.width_var.get() else None
            height = int(self.height_var.get()) if self.height_var.get() else None
            start_time = float(self.start_time_var.get()) if self.start_time_var.get() else 0
            end_time = float(self.end_time_var.get()) if self.end_time_var.get() else None
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid parameter: {e}")
            return
        
        # Initialize batch processor and find files
        processor = BatchProcessor()
        
        try:
            video_files = processor.find_video_files(
                self.input_file_var.get(), 
                self.recursive_var.get()
            )
            
            if not video_files:
                messagebox.showerror("Error", "No video files found in the specified path.")
                return
            
            # Confirm batch processing
            message = f"Found {len(video_files)} video file(s).\n\nProceed with batch conversion?"
            if not messagebox.askyesno("Batch Conversion", message):
                return
            
            # Prepare batch
            batch_items = processor.prepare_batch(
                source_path=self.input_file_var.get(),
                output_dir=self.output_file_var.get(),
                target_format=format_enum,
                preserve_structure=self.preserve_structure_var.get(),
                overwrite=self.overwrite_var.get()
            )
            
            # Update UI state
            self.convert_btn.configure(state="disabled")
            self.cancel_btn.configure(state="normal")
            self.conversion_cancelled = False
            self.batch_processor = processor
            self.status_var.set("Starting batch conversion...")
            self.eta_var.set("")
            
            # Start batch conversion in background thread
            conversion_options = {
                'format': self.format_var.get().lower(),
                'fps': fps,
                'width': width,
                'height': height,
                'start_time': start_time,
                'end_time': end_time,
                'should_crop': bool(width or height or start_time > 0 or end_time),
                'should_mute': self.mute_var.get(),
                'should_loop': self.loop_var.get(),
                'lossy_compression': self.lossy_var.get()
            }
            
            self.current_conversion_thread = threading.Thread(
                target=self._run_batch_conversion,
                args=(conversion_options,),
                daemon=True
            )
            self.current_conversion_thread.start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to prepare batch conversion: {e}")
    
    def _run_single_conversion(self, format_enum, fps, width, height, start_time, end_time):
        """Run conversion in background thread."""
        try:
            self.converter.convert_with_progress(
                input_path=self.input_file_var.get(),
                output_path=self.output_file_var.get(),
                format_type=format_enum,
                fps=fps,
                width=width,
                height=height,
                start_time=start_time,
                end_time=end_time,
                should_crop=bool(width or height or start_time > 0 or end_time),
                should_mute=self.mute_var.get(),
                should_loop=self.loop_var.get(),
                lossy_compression=self.lossy_var.get(),
                progress_callback=self.progress_callback
            )
            
            if not self.conversion_cancelled:
                # Show completion message
                output_size = os.path.getsize(self.output_file_var.get()) / (1024 * 1024)
                self.root.after(0, lambda: messagebox.showinfo(
                    "Conversion Complete", 
                    f"✅ Video converted successfully!\n\n"
                    f"📁 Output: {self.output_file_var.get()}\n"
                    f"📊 Size: {output_size:.2f} MB"
                ))
                
        except Exception as e:
            if not self.conversion_cancelled:
                self.root.after(0, lambda: messagebox.showerror(
                    "Conversion Error", 
                    f"❌ Conversion failed:\n\n{str(e)}"
                ))
                self.root.after(0, self._conversion_finished)
    
    def _run_batch_conversion(self, conversion_options):
        """Run batch conversion in background thread."""
        try:
            def batch_progress_callback(progress):
                """Handle batch progress updates."""
                if self.conversion_cancelled:
                    self.batch_processor.cancel_batch()
                    return
                
                # Update UI with batch progress
                action = f"[{progress.files_completed + 1}/{progress.total_files}] {progress.current_action}"
                overall_progress = progress.overall_progress
                
                if progress.estimated_time_remaining > 0:
                    eta = f"{progress.estimated_time_remaining:.0f}s"
                else:
                    eta = None
                
                self.root.after(0, self._update_progress, action, overall_progress, eta)
            
            # Process the batch
            results = self.batch_processor.process_batch(
                conversion_options, 
                batch_progress_callback
            )
            
            if not self.conversion_cancelled:
                # Show completion message
                self.root.after(0, lambda: messagebox.showinfo(
                    "Batch Conversion Complete", 
                    f"✅ Batch conversion completed!\n\n"
                    f"📊 Results:\n"
                    f"   Total files: {results['total_files']}\n"
                    f"   ✅ Completed: {results['completed']}\n"
                    f"   ❌ Failed: {results['failed']}\n"
                    f"   ⏭️ Skipped: {results['skipped']}\n"
                    f"   ⏱️ Processing time: {results['processing_time']:.1f}s\n\n"
                    f"📁 Output folder: {self.output_file_var.get()}"
                ))
                self.root.after(0, self._conversion_finished)
                
        except Exception as e:
            if not self.conversion_cancelled:
                self.root.after(0, lambda: messagebox.showerror(
                    "Batch Conversion Error", 
                    f"❌ Batch conversion failed:\n\n{str(e)}"
                ))
                self.root.after(0, self._conversion_finished)
    
    def cancel_conversion(self):
        """Cancel ongoing conversion."""
        self.conversion_cancelled = True
        self.status_var.set("❌ Conversion cancelled")
        self.eta_var.set("")
        self._conversion_finished()
    
    def _conversion_finished(self):
        """Reset UI after conversion finishes."""
        self.convert_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        if CTK_AVAILABLE:
            self.progress_bar.set(0)
        else:
            self.progress_var.set(0)
    
    def create_attribution_footer(self):
        """Create the attribution footer."""
        if CTK_AVAILABLE:
            footer_frame = ctk.CTkFrame(self.root)
        else:
            footer_frame = ttk.Frame(self.root)
        footer_frame.grid(row=4, column=0, sticky="ew", padx=10, pady=5)
        footer_frame.columnconfigure(1, weight=1)
        
        # Created by text
        if CTK_AVAILABLE:
            created_label = ctk.CTkLabel(
                footer_frame, 
                text="Created by Jayaram Yalla",
                font=ctk.CTkFont(size=10)
            )
        else:
            created_label = ttk.Label(footer_frame, text="Created by Jayaram Yalla")
        created_label.grid(row=0, column=0, padx=10, pady=2, sticky="w")
        
        # LinkedIn link button
        if CTK_AVAILABLE:
            linkedin_button = ctk.CTkButton(
                footer_frame,
                text="LinkedIn Profile",
                width=120,
                height=24,
                font=ctk.CTkFont(size=10),
                command=self.open_linkedin_profile
            )
        else:
            linkedin_button = ttk.Button(
                footer_frame,
                text="LinkedIn Profile",
                command=self.open_linkedin_profile
            )
        linkedin_button.grid(row=0, column=2, padx=10, pady=2, sticky="e")
    
    def open_linkedin_profile(self):
        """Open LinkedIn profile in browser."""
        import webbrowser
        webbrowser.open("https://www.linkedin.com/in/jayaramyalla/")
    
    def run(self):
        """Start the GUI application."""
        self.root.mainloop()


def main():
    """Main entry point for GUI application."""
    app = VideoConverterGUI()
    app.run()


if __name__ == "__main__":
    main()
