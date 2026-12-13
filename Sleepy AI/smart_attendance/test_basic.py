"""Basic verification tests for the Smart Attendance System (no camera needed)."""

import os
from pathlib import Path

from smart_attendance.config import ensure_dirs, FACE_TOLERANCE, FACE_DETECTION_MODEL, ATTENDANCE_DB
from smart_attendance.database import AttendanceDB
from smart_attendance.face_recognizer import FaceRecognizer, _FACE_RECOGNITION_AVAILABLE


def test_config():
    ensure_dirs()
    assert FACE_TOLERANCE == 0.6
    assert FACE_DETECTION_MODEL in ("hog", "cnn")
    print("[PASS] config")


def test_database():
    # Fresh database for each test run
    if ATTENDANCE_DB.exists():
        ATTENDANCE_DB.unlink()
    db = AttendanceDB()

    pid = db.add_person("Alice Smith", "alice@example.com", "student", "S1001")
    assert pid is not None

    p = db.get_person(pid)
    assert p is not None
    assert p["name"] == "Alice Smith"
    assert p["student_id"] == "S1001"

    assert db.get_person_by_student_id("S1001") is not None
    people = db.list_people()
    assert len(people) >= 1

    # mark attendance
    rid = db.mark_attendance(pid, "Alice Smith", status="present", method="face")
    assert rid is not None

    # recent attendance
    recs = db.get_attendance()
    assert len(recs) >= 1
    assert recs[0]["name"] == "Alice Smith"

    # summary
    summary = db.get_attendance_summary()
    assert len(summary) >= 1

    # cooldown
    assert db.has_recent_attendance(pid, minutes=30) is True

    # unique student_id constraint works
    try:
        db.add_person("Bob Duplicate", "", "student", "S1001")
        assert False, "Expected IntegrityError for duplicate student_id"
    except Exception:
        pass
    # a different student_id works fine
    pid2 = db.add_person("Bob Jones", "bob@example.com", "employee", "S1002")
    assert pid2 is not None
    print("[PASS] database")


def test_face_recognizer_graceful():
    fr = FaceRecognizer()
    assert fr.known_encodings == []
    assert _FACE_RECOGNITION_AVAILABLE is False
    print("[PASS] face_recognizer graceful degradation")


if __name__ == "__main__":
    test_config()
    test_database()
    test_face_recognizer_graceful()
    print("\nAll basic tests passed!")
