"""Real-time attendance marking using face recognition."""

import cv2
from datetime import datetime

from smart_attendance.config import (
    VIDEO_SOURCE,
    FRAME_WIDTH,
    FRAME_HEIGHT,
    FRAME_SKIP,
    ATTENDANCE_COOLDOWN_MINUTES,
    LATE_THRESHOLD_MINUTES,
)
from smart_attendance.database import AttendanceDB
from smart_attendance.face_recognizer import FaceRecognizer


def run_attendance(camera_index: int = VIDEO_SOURCE,
                   cooldown_minutes: int = ATTENDANCE_COOLDOWN_MINUTES,
                   late_threshold_minutes: int = LATE_THRESHOLD_MINUTES,
                   display: bool = True) -> None:
    """Run the attendance marking loop.

    Args:
        camera_index: Index of the webcam.
        cooldown_minutes: Minutes before a person can be marked again.
        late_threshold_minutes: Minutes after which a mark is 'late'.
        display: Whether to show the webcam preview window.
    """
    db = AttendanceDB()
    recognizer = FaceRecognizer()

    if not recognizer.known_encodings:
        print("[WARNING] No enrolled faces found. Please enroll people first.")
        print("[INFO] Run: python -m smart_attendance.enroll --name ... --student-id ...")
        return

    cap = cv2.VideoCapture(camera_index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

    if not cap.isOpened():
        print("[ERROR] Could not open webcam.")
        return

    print("[INFO] Starting attendance marking. Press 'q' to quit.")
    frame_count = 0
    recently_marked: dict = {}  # person_id -> timestamp

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to read frame.")
            break

        frame_count += 1
        # Process only every Nth frame for performance
        if frame_count % FRAME_SKIP != 0:
            if display:
                cv2.imshow("Attendance - Smart Attendance", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
            continue

        results = recognizer.recognize(frame)

        now = datetime.now()
        for res in results:
            name = res["name"]
            person_id = res["person_id"]
            confidence = res.get("confidence", 0.0)

            if person_id is None or name == "Unknown":
                continue

            # Cooldown check
            last_mark = recently_marked.get(person_id)
            if last_mark is not None:
                elapsed = (now - last_mark).total_seconds() / 60.0
                if elapsed < cooldown_minutes:
                    continue

            # Determine status
            status = "present"
            if now.hour >= 9 and now.minute > late_threshold_minutes:
                status = "late"

            db.mark_attendance(
                person_id=person_id,
                name=name,
                status=status,
                method="face",
                check_time=now,
            )
            recently_marked[person_id] = now
            print(f"[ATTENDANCE] {name} marked as {status} (confidence: {confidence:.2f})")

        if display:
            frame = recognizer.draw_results(frame, results)
            cv2.imshow("Attendance - Smart Attendance", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()
    print("[INFO] Attendance marking stopped.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Mark attendance via face recognition")
    parser.add_argument("--camera", type=int, default=VIDEO_SOURCE, help="Camera index")
    parser.add_argument("--cooldown", type=int, default=ATTENDANCE_COOLDOWN_MINUTES,
                        help="Cooldown minutes between marks")
    parser.add_argument("--late-threshold", type=int, default=LATE_THRESHOLD_MINUTES,
                        help="Minutes after which a mark is considered late")
    parser.add_argument("--no-display", action="store_true", help="Run without display window")
    args = parser.parse_args()

    run_attendance(
        camera_index=args.camera,
        cooldown_minutes=args.cooldown,
        late_threshold_minutes=args.late_threshold,
        display=not args.no_display,
    )