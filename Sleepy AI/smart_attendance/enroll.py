"""Capture and enroll a new person's face for the attendance system."""

import cv2
from pathlib import Path

from smart_attendance.config import FACES_DIR, ensure_dirs, VIDEO_SOURCE
from smart_attendance.database import AttendanceDB
from smart_attendance.face_recognizer import FaceRecognizer


def enroll_person(name: str, student_id: str, email: str = "", role: str = "student",
                  num_samples: int = 30, camera_index: int = VIDEO_SOURCE) -> None:
    """Capture faces from the webcam and enroll a new person.

    Args:
        name: Full name of the person.
        student_id: Unique student/employee ID.
        email: Optional email address.
        role: 'student' or 'employee'.
        num_samples: Number of face samples to capture.
        camera_index: Index of the webcam to use.
    """
    ensure_dirs()
    db = AttendanceDB()

    # Check for duplicate student_id
    if student_id and db.get_person_by_student_id(student_id):
        print(f"[ERROR] A person with student_id '{student_id}' already exists.")
        return

    face_dir = FACES_DIR / f"{student_id or name}".replace(" ", "_")
    face_dir.mkdir(parents=True, exist_ok=True)

    recognizer = FaceRecognizer()
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print("[ERROR] Could not open webcam.")
        return

    print(f"[INFO] Enrolling '{name}' (ID: {student_id}). Press 'q' to quit early.")
    print(f"[INFO] Capturing {num_samples} samples... Look at the camera.")

    count = 0
    encodings = []

    while count < num_samples:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to read frame from webcam.")
            break

        locations = recognizer.detect_faces(frame)
        frame_encodings = recognizer.encode_frame(frame)

        for encoding, loc in zip(frame_encodings, locations):
            top, right, bottom, left = loc
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(
                frame,
                f"Capturing {count + 1}/{num_samples}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )
            encodings.append(encoding)
            count += 1
            if count >= num_samples:
                break

        cv2.imshow("Enrollment - Smart Attendance", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

    if not encodings:
        print("[ERROR] No faces captured. Enrollment aborted.")
        return

    # Use the average of all captured encodings as the representative encoding
    import numpy as np
    avg_encoding = np.mean(encodings, axis=0)

    # Save encoding to the recognizer and persist
    person_id = db.add_person(
        name=name,
        email=email,
        role=role,
        student_id=student_id,
        face_encoding_path=str(face_dir),
    )
    recognizer.add_known_face(avg_encoding, name, person_id)
    recognizer.save()

    print(f"[SUCCESS] Enrolled '{name}' with id={person_id}.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Enroll a new person's face")
    parser.add_argument("--name", required=True, help="Full name")
    parser.add_argument("--student-id", required=True, help="Student/employee ID")
    parser.add_argument("--email", default="", help="Email address")
    parser.add_argument("--role", default="student", help="Role: student or employee")
    parser.add_argument("--samples", type=int, default=30, help="Number of face samples")
    parser.add_argument("--camera", type=int, default=VIDEO_SOURCE, help="Camera index")
    args = parser.parse_args()

    enroll_person(
        name=args.name,
        student_id=args.student_id,
        email=args.email,
        role=args.role,
        num_samples=args.samples,
        camera_index=args.camera,
    )