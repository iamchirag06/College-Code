# Smart Attendance System

A local, face-recognition based attendance tracking system for students or employees. Built with Python, OpenCV, the `face_recognition` library, and SQLite.

## Features

- **Face enrollment** — Capture and store face encodings from a webcam
- **Automatic attendance marking** — Real-time recognition marks present/late status
- **Cooldown protection** — Prevents duplicate marks within a configurable window
- **SQLite database** — Stores people, attendance records, and history
- **CSV export** — Export attendance and people data
- **CLI** — Simple command-line interface for all operations

## Project Structure

```
smart_attendance/
├── __init__.py
├── __main__.py       # Entry point: python -m smart_attendance
├── cli.py            # Command-line interface
├── config.py         # Configuration settings
├── database.py       # SQLite database layer
├── face_recognizer.py  # Face recognition logic
├── enroll.py         # Face enrollment script
├── mark_attendance.py  # Real-time attendance marking
└── reports.py        # Reports and CSV export
data/                 # Created at runtime (faces, encodings, db, exports)
requirements.txt
README.md
```

## Installation

```bash
# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

> **Note:** `face_recognition` depends on `dlib`, which requires CMake and a C++ compiler on some systems. On Windows, you may need to install [Visual C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) or use a prebuilt wheel.

## Usage

Run all commands via the package entry point:

```bash
python -m smart_attendance --help
```

### 1. Enroll a person

Capture face samples from the webcam and enroll a new student/employee:

```bash
python -m smart_attendance enroll --name "Alice Smith" --student-id S1001 --email alice@example.com --role student --samples 30
```

Press `q` during enrollment to quit early.

### 2. Mark attendance

Start the webcam and mark attendance in real time:

```bash
python -m smart_attendance mark
```

Options:
- `--camera` — Camera index (default: 0)
- `--cooldown` — Minutes before a person can be marked again (default: 30)
- `--late-threshold` — Minutes after which a mark is "late" (default: 30)
- `--no-display` — Run without the OpenCV preview window

Press `q` to stop.

### 3. View daily summary

```bash
python -m smart_attendance summary --date 2024-01-15
```

### 4. List recent attendance

```bash
python -m smart_attendance recent --limit 20
```

### 5. Export to CSV

```bash
# Export all attendance
python -m smart_attendance export

# Export a specific date
python -m smart_attendance export --date 2024-01-15

# Export people
python -m smart_attendance export --people
```

Files are written to `data/exports/`.

## How It Works

1. **Enrollment**: The webcam captures multiple face samples. The system computes a face encoding (128-D vector) using `face_recognition` and averages the samples into a single representative encoding, stored in `data/encodings.pkl`. Person details go into the SQLite database.
2. **Marking**: The webcam stream is processed frame-by-frame. Faces are detected, encoded, and compared against known encodings using Euclidean distance with a configurable tolerance. Matches within tolerance are marked present/late with a cooldown to prevent duplicate entries.
3. **Storage**: All attendance records are stored in `data/attendance.db` and can be exported to CSV.

## Configuration

Edit `smart_attendance/config.py` to adjust:
- `FACE_TOLERANCE` — Matching strictness (lower = stricter, default 0.6)
- `FACE_DETECTION_MODEL` — `"hog"` for CPU or `"cnn"` for GPU
- `ATTENDANCE_COOLDOWN_MINUTES` — Duplicate prevention window
- `LATE_THRESHOLD_MINUTES` — When a mark becomes "late"

## License

MIT