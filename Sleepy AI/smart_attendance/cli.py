"""Command-line interface for the Smart Attendance System."""

import argparse
import sys

from smart_attendance.database import AttendanceDB
from smart_attendance.reports import export_attendance_csv, export_people_csv, print_daily_summary, list_recent_attendance
from smart_attendance.enroll import enroll_person
from smart_attendance.mark_attendance import run_attendance


def cmd_enroll(args: argparse.Namespace) -> None:
    enroll_person(
        name=args.name,
        student_id=args.student_id,
        email=args.email,
        role=args.role,
        num_samples=args.samples,
        camera_index=args.camera,
    )


def cmd_mark(args: argparse.Namespace) -> None:
    run_attendance(
        camera_index=args.camera,
        cooldown_minutes=args.cooldown,
        late_threshold_minutes=args.late_threshold,
        display=not args.no_display,
    )


def cmd_summary(args: argparse.Namespace) -> None:
    db = AttendanceDB()
    print_daily_summary(db, date=args.date)


def cmd_export(args: argparse.Namespace) -> None:
    db = AttendanceDB()
    if args.people:
        path = export_people_csv(db, output_path=args.output)
    else:
        path = export_attendance_csv(db, date=args.date, output_path=args.output)
    print(f"[INFO] Exported to {path}")


def cmd_recent(args: argparse.Namespace) -> None:
    db = AttendanceDB()
    list_recent_attendance(db, limit=args.limit)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Smart Attendance System - Face recognition based attendance tracking"
    )
    sub = parser.add_subparsers(dest="command", help="Available commands")

    # enroll
    p_enroll = sub.add_parser("enroll", help="Enroll a new person's face")
    p_enroll.add_argument("--name", required=True, help="Full name")
    p_enroll.add_argument("--student-id", required=True, dest="student_id", help="Student/employee ID")
    p_enroll.add_argument("--email", default="", help="Email address")
    p_enroll.add_argument("--role", default="student", help="Role: student or employee")
    p_enroll.add_argument("--samples", type=int, default=30, help="Number of face samples to capture")
    p_enroll.add_argument("--camera", type=int, default=0, help="Camera index")
    p_enroll.set_defaults(func=cmd_enroll)

    # mark
    p_mark = sub.add_parser("mark", help="Run real-time attendance marking")
    p_mark.add_argument("--camera", type=int, default=0, help="Camera index")
    p_mark.add_argument("--cooldown", type=int, default=30, help="Cooldown minutes between marks")
    p_mark.add_argument("--late-threshold", type=int, default=30, help="Minutes after which a mark is late")
    p_mark.add_argument("--no-display", action="store_true", help="Run without display window")
    p_mark.set_defaults(func=cmd_mark)

    # summary
    p_summary = sub.add_parser("summary", help="Print daily attendance summary")
    p_summary.add_argument("--date", default=None, help="Date (YYYY-MM-DD). Defaults to today")
    p_summary.set_defaults(func=cmd_summary)

    # export
    p_export = sub.add_parser("export", help="Export data to CSV")
    p_export.add_argument("--date", default=None, help="Date (YYYY-MM-DD) to export; omit for all")
    p_export.add_argument("--people", action="store_true", help="Export people instead of attendance")
    p_export.add_argument("--output", default=None, help="Output CSV path")
    p_export.set_defaults(func=cmd_export)

    # recent
    p_recent = sub.add_parser("recent", help="List recent attendance records")
    p_recent.add_argument("--limit", type=int, default=20, help="Number of records to show")
    p_recent.set_defaults(func=cmd_recent)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 1
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())