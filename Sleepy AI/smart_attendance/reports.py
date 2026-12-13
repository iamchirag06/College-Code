"""Reports and export utilities for the Smart Attendance System."""

import csv
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from smart_attendance.config import EXPORTS_DIR, EXPORT_DATE_FORMAT, EXPORT_DATETIME_FORMAT
from smart_attendance.database import AttendanceDB


def export_attendance_csv(
    db: AttendanceDB,
    date: Optional[str] = None,
    output_path: Optional[Path] = None,
) -> Path:
    """Export attendance records to CSV.

    Args:
        db: Database instance.
        date: Optional date string (YYYY-MM-DD). If None, exports all records.
        output_path: Optional output path. Defaults to data/exports/attendance_<date>.csv.

    Returns:
        Path to the written CSV file.
    """
    records = db.get_attendance(date=date)
    if output_path is None:
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        suffix = date if date else "all"
        output_path = EXPORTS_DIR / f"attendance_{suffix}.csv"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = ["id", "person_id", "name", "date", "time", "status", "method"]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in records:
            writer.writerow({k: row.get(k, "") for k in fieldnames})

    return output_path


def export_people_csv(
    db: AttendanceDB,
    output_path: Optional[Path] = None,
) -> Path:
    """Export enrolled people to CSV."""
    people = db.list_people(active_only=False)
    if output_path is None:
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        output_path = EXPORTS_DIR / "people.csv"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = ["id", "name", "email", "role", "student_id", "active", "created_at"]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in people:
            writer.writerow({k: row.get(k, "") for k in fieldnames})

    return output_path


def print_daily_summary(db: AttendanceDB, date: Optional[str] = None) -> None:
    """Print a daily attendance summary to the console."""
    if date is None:
        date = datetime.now().strftime(EXPORT_DATE_FORMAT)

    summary = db.get_attendance_summary(date=date)
    records = db.get_attendance(date=date)

    present = sum(1 for r in records if r["status"] == "present")
    late = sum(1 for r in records if r["status"] == "late")

    print(f"\n=== Attendance Summary for {date} ===")
    print(f"Total marks: {len(records)}")
    print(f"Present: {present}")
    print(f"Late: {late}")
    print(f"Absent (enrolled but no mark): {len([p for p in summary if p['total_marks'] == 0])}")
    print("\nPer-person detail:")
    print(f"{'ID':<5} {'Name':<25} {'Student ID':<15} {'Role':<10} {'Marks':<7} {'Last Time'}")
    print("-" * 75)
    for p in summary:
        print(
            f"{p['id']:<5} {p['name']:<25} {str(p['student_id'] or ''):<15} "
            f"{p['role']:<10} {p['total_marks']:<7} {p['last_time'] or '-'}"
        )
    print()


def list_recent_attendance(db: AttendanceDB, limit: int = 20) -> None:
    """Print the most recent attendance records."""
    records = db.get_attendance()[:limit]
    print(f"\n=== Recent Attendance (last {limit}) ===")
    print(f"{'ID':<5} {'Name':<25} {'Date':<12} {'Time':<10} {'Status':<10} {'Method'}")
    print("-" * 70)
    for r in records:
        print(
            f"{r['id']:<5} {r['name']:<25} {r['date']:<12} {r['time']:<10} "
            f"{r['status']:<10} {r['method']}"
        )
    print()