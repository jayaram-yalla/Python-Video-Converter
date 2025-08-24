"""Batch processing utilities for handling multiple video files."""

import os
import time
from pathlib import Path
from typing import List, Optional, Callable, Dict, Any
from dataclasses import dataclass

from ..video_types import Format, ConversionOptions
from ..video_converter import VideoConverter


@dataclass
class BatchItem:
    """Represents a single item in a batch conversion."""
    input_path: str
    output_path: str
    relative_path: str  # Relative path from source directory
    size_mb: float = 0.0
    status: str = "pending"  # pending, processing, completed, failed, skipped
    error_message: str = ""
    processing_time: float = 0.0


@dataclass
class BatchProgress:
    """Progress information for batch processing."""
    current_file: str
    current_file_progress: float
    files_completed: int
    total_files: int
    overall_progress: float
    current_action: str
    time_elapsed: float
    estimated_time_remaining: float


class BatchProcessor:
    """Handles batch processing of video files."""
    
    # Supported video file extensions
    SUPPORTED_EXTENSIONS = {
        '.mp4', '.mov', '.avi', '.mkv', '.webm', '.flv', '.wmv', 
        '.m4v', '.3gp', '.mpg', '.mpeg', '.ts', '.mts', '.m2ts',
        '.vob', '.ogv', '.asf', '.rm', '.rmvb', '.divx', '.xvid'
    }
    
    def __init__(self):
        self.converter = VideoConverter()
        self.batch_items: List[BatchItem] = []
        self.is_cancelled = False
        self.current_item_index = 0
        self.batch_start_time = 0.0
        
    def find_video_files(self, source_path: str, recursive: bool = True) -> List[str]:
        """
        Find all video files in a directory or return single file.
        
        Args:
            source_path: Path to file or directory
            recursive: Whether to search subdirectories
            
        Returns:
            List of video file paths
        """
        video_files = []
        source_path = Path(source_path)
        
        if source_path.is_file():
            # Single file
            if source_path.suffix.lower() in self.SUPPORTED_EXTENSIONS:
                video_files.append(str(source_path))
            return video_files
        
        elif source_path.is_dir():
            # Directory - find all video files
            if recursive:
                # Recursive search
                for file_path in source_path.rglob('*'):
                    if (file_path.is_file() and 
                        file_path.suffix.lower() in self.SUPPORTED_EXTENSIONS):
                        video_files.append(str(file_path))
            else:
                # Only current directory
                for file_path in source_path.iterdir():
                    if (file_path.is_file() and 
                        file_path.suffix.lower() in self.SUPPORTED_EXTENSIONS):
                        video_files.append(str(file_path))
        
        return sorted(video_files)
    
    def prepare_batch(
        self, 
        source_path: str, 
        output_dir: str,
        target_format: Format,
        preserve_structure: bool = True,
        overwrite: bool = False
    ) -> List[BatchItem]:
        """
        Prepare batch items for processing.
        
        Args:
            source_path: Source file or directory
            output_dir: Output directory
            target_format: Target format for conversion
            preserve_structure: Whether to preserve directory structure
            overwrite: Whether to overwrite existing files
            
        Returns:
            List of batch items
        """
        video_files = self.find_video_files(source_path)
        source_path = Path(source_path)
        output_dir = Path(output_dir)
        
        # Ensure output directory exists
        output_dir.mkdir(parents=True, exist_ok=True)
        
        batch_items = []
        
        for video_file in video_files:
            video_path = Path(video_file)
            
            # Calculate relative path and output path
            if source_path.is_file():
                # Single file - use filename only
                relative_path = video_path.stem
                output_path = output_dir / f"{video_path.stem}.{target_format.value}"
            else:
                # Multiple files - preserve or flatten structure
                if preserve_structure:
                    # Preserve directory structure
                    relative_path = video_path.relative_to(source_path)
                    output_subdir = output_dir / relative_path.parent
                    output_subdir.mkdir(parents=True, exist_ok=True)
                    output_path = output_subdir / f"{video_path.stem}.{target_format.value}"
                else:
                    # Flatten to output directory
                    relative_path = video_path.name
                    output_path = output_dir / f"{video_path.stem}.{target_format.value}"
            
            # Check if file already exists
            status = "pending"
            if output_path.exists() and not overwrite:
                status = "skipped"
            
            # Get file size
            try:
                size_mb = video_path.stat().st_size / (1024 * 1024)
            except OSError:
                size_mb = 0.0
            
            batch_item = BatchItem(
                input_path=str(video_path),
                output_path=str(output_path),
                relative_path=str(relative_path),
                size_mb=size_mb,
                status=status
            )
            batch_items.append(batch_item)
        
        self.batch_items = batch_items
        return batch_items
    
    def process_batch(
        self,
        conversion_options: Dict[str, Any],
        progress_callback: Optional[Callable[[BatchProgress], None]] = None
    ) -> Dict[str, Any]:
        """
        Process all items in the batch.
        
        Args:
            conversion_options: Options for video conversion
            progress_callback: Callback for progress updates
            
        Returns:
            Dictionary with batch processing results
        """
        if not self.batch_items:
            return {"error": "No items to process"}
        
        self.is_cancelled = False
        self.batch_start_time = time.time()
        
        results = {
            "total_files": len(self.batch_items),
            "completed": 0,
            "failed": 0,
            "skipped": 0,
            "errors": [],
            "processing_time": 0.0
        }
        
        for i, item in enumerate(self.batch_items):
            if self.is_cancelled:
                break
            
            self.current_item_index = i
            
            # Skip if already marked as skipped
            if item.status == "skipped":
                results["skipped"] += 1
                self._update_progress(item, 1.0, "Skipped", progress_callback)
                continue
            
            # Process the item
            item.status = "processing"
            item_start_time = time.time()
            
            try:
                # Create progress callback for this item
                def item_progress_callback(action: str, progress: float, estimate: str = None):
                    self._update_progress(item, progress, action, progress_callback, estimate)
                
                # Extract format and create clean conversion options
                format_str = conversion_options.get('format', 'mp4')
                format_enum = Format(format_str)
                
                # Create clean conversion options without 'format'
                clean_options = {k: v for k, v in conversion_options.items() if k != 'format'}
                
                # Set up conversion options
                options = ConversionOptions(
                    input_path=item.input_path,
                    output_path=item.output_path,
                    on_progress=item_progress_callback,
                    **clean_options
                )
                
                # Convert the file
                result_path = self.converter.convert(
                    options.input_path,
                    options.output_path,
                    format_enum,
                    **clean_options
                )
                
                if result_path and os.path.exists(result_path):
                    item.status = "completed"
                    item.processing_time = time.time() - item_start_time
                    results["completed"] += 1
                else:
                    item.status = "failed"
                    item.error_message = "Output file not created"
                    results["failed"] += 1
                    results["errors"].append(f"{item.relative_path}: Output file not created")
                
            except Exception as e:
                item.status = "failed"
                item.error_message = str(e)
                item.processing_time = time.time() - item_start_time
                results["failed"] += 1
                results["errors"].append(f"{item.relative_path}: {str(e)}")
            
            # Final progress update for this item
            self._update_progress(item, 1.0, f"✅ {item.status.title()}", progress_callback)
        
        results["processing_time"] = time.time() - self.batch_start_time
        return results
    
    def cancel_batch(self):
        """Cancel the current batch processing."""
        self.is_cancelled = True
    
    def _update_progress(
        self, 
        current_item: BatchItem, 
        item_progress: float, 
        action: str,
        progress_callback: Optional[Callable[[BatchProgress], None]],
        estimate: str = None
    ):
        """Update batch progress."""
        if not progress_callback:
            return
        
        # Calculate overall progress
        completed_items = sum(1 for item in self.batch_items[:self.current_item_index] 
                            if item.status in ["completed", "failed", "skipped"])
        
        overall_progress = (completed_items + item_progress) / len(self.batch_items)
        
        # Calculate time estimates
        elapsed_time = time.time() - self.batch_start_time
        if overall_progress > 0:
            estimated_total_time = elapsed_time / overall_progress
            estimated_remaining = estimated_total_time - elapsed_time
        else:
            estimated_remaining = 0.0
        
        batch_progress = BatchProgress(
            current_file=current_item.relative_path,
            current_file_progress=item_progress,
            files_completed=completed_items,
            total_files=len(self.batch_items),
            overall_progress=overall_progress,
            current_action=action,
            time_elapsed=elapsed_time,
            estimated_time_remaining=max(0, estimated_remaining)
        )
        
        progress_callback(batch_progress)
    
    def get_batch_summary(self) -> Dict[str, Any]:
        """Get summary of batch processing results."""
        total = len(self.batch_items)
        completed = sum(1 for item in self.batch_items if item.status == "completed")
        failed = sum(1 for item in self.batch_items if item.status == "failed")
        skipped = sum(1 for item in self.batch_items if item.status == "skipped")
        pending = sum(1 for item in self.batch_items if item.status == "pending")
        
        total_size_mb = sum(item.size_mb for item in self.batch_items)
        completed_size_mb = sum(item.size_mb for item in self.batch_items if item.status == "completed")
        
        return {
            "total_files": total,
            "completed": completed,
            "failed": failed,
            "skipped": skipped,
            "pending": pending,
            "total_size_mb": total_size_mb,
            "completed_size_mb": completed_size_mb,
            "success_rate": (completed / total * 100) if total > 0 else 0,
            "items": self.batch_items
        }
