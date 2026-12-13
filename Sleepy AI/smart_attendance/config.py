"""Configuration settings for the Smart Attendance System."""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# Data directories
DATA_DIR = BASE_DIR / "data"
FACES_DIR = DATA_DIR / "faces"
ENCODINGS_FILE = DATA_DIR / "encodings.pkl"
ATTENDANCE_DB = DATA_DIR / "attendance.db"
EXPORTS_DIR = DATA_DIR / "exports"

# Face recognition settings
FACE_TOLERANCE = 0.6  # Lower = stricter matching
FACE_DETECTION_MODEL = "hog"  # "hog" (CPU) or "cnn" (GPU)
VIDEO_SOURCE = 0  # Default webcam
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FRAME_SKIP = 3  # Process every Nth frame for performance

# Attendance settings
ATTENDANCE_COOLDOWN_MINUTES = 30  # Prevent duplicate marks within this window
LATE_THRESHOLD_MINUTES = 30  # After this, mark as late

# CSV export settings
EXPORT_DATE_FORMAT = "%Y-%m-%d"
EXPORT_DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def ensure_dirs():
    """Create required directories if they don't exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FACES_DIR.mkdir(parents=True, exist_ok=True)
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)