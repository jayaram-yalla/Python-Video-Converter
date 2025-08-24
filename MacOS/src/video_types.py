"""Type definitions for the video converter."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Callable, Any


class Format(Enum):
    """Supported video formats."""
    GIF = "gif"
    MP4 = "mp4"
    WEBM = "webm"
    APNG = "apng"
    HEVC = "hevc"
    AV1 = "av1"


class Encoding(Enum):
    """Supported video encodings."""
    H264 = "h264"
    HEVC = "hevc"
    PRORES422 = "prores422"
    PRORES4444 = "prores4444"


@dataclass
class ConversionOptions:
    """Options for video conversion."""
    input_path: str
    output_path: str
    start_time: float = 0.0
    end_time: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None
    fps: int = 30
    should_crop: bool = False
    should_mute: bool = False
    should_loop: bool = True
    lossy_compression: bool = False
    
    # Callbacks
    on_progress: Optional[Callable[[str, float, Optional[str]], None]] = None
    on_cancel: Optional[Callable[[], None]] = None


@dataclass
class ProgressInfo:
    """Progress information for conversion."""
    progress: float  # 0.0 to 1.0
    action: str  # "Converting", "Compressing", etc.
    estimate: Optional[str] = None  # Time remaining estimate


@dataclass
class VideoInfo:
    """Information about a video file."""
    width: int
    height: int
    duration: float
    fps: float
    encoding: Optional[str] = None
    has_audio: bool = True
