"""Face recognition module using the face_recognition library.

If the optional ``face_recognition`` / ``dlib`` stack is not available
(e.g. on Windows without Visual C++ Build Tools), this module degrades
gracefully: enrollment and recognition raise a clear error instead of
crashing with an ImportError.
"""

import pickle
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any

import cv2
import numpy as np

try:
    import face_recognition
    _FACE_RECOGNITION_AVAILABLE = True
except ImportError:  # pragma: no cover - depends on environment
    face_recognition = None  # type: ignore
    _FACE_RECOGNITION_AVAILABLE = False

from smart_attendance.config import (
    ENCODINGS_FILE,
    FACE_TOLERANCE,
    FACE_DETECTION_MODEL,
    FRAME_WIDTH,
    FRAME_HEIGHT,
)


def _require_face_recognition() -> None:
    """Raise a helpful error if face_recognition is not installed."""
    if not _FACE_RECOGNITION_AVAILABLE:
        raise ImportError(
            "face_recognition (and dlib) is not installed. "
            "On Windows, install Visual C++ Build Tools first, then run: "
            "pip install face-recognition"
        )


class FaceRecognizer:
    """Encodes known faces and recognizes faces in frames."""

    def __init__(self, encodings_file: Path = ENCODINGS_FILE, tolerance: float = FACE_TOLERANCE):
        self.encodings_file = encodings_file
        self.tolerance = tolerance
        self.known_encodings: List[np.ndarray] = []
        self.known_names: List[str] = []
        self.known_ids: List[int] = []
        self._load()

    # ------------------------------------------------------------------ #
    # Persistence
    # ------------------------------------------------------------------ #
    def _load(self) -> None:
        """Load saved encodings from disk if present."""
        if self.encodings_file.exists():
            try:
                with open(self.encodings_file, "rb") as f:
                    data = pickle.load(f)
                self.known_encodings = data.get("encodings", [])
                self.known_names = data.get("names", [])
                self.known_ids = data.get("ids", [])
            except Exception:
                self.known_encodings = []
                self.known_names = []
                self.known_ids = []

    def save(self) -> None:
        """Persist encodings to disk."""
        data = {
            "encodings": self.known_encodings,
            "names": self.known_names,
            "ids": self.known_ids,
        }
        self.encodings_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.encodings_file, "wb") as f:
            pickle.dump(data, f)

    # ------------------------------------------------------------------ #
    # Encoding
    # ------------------------------------------------------------------ #
    @staticmethod
    def encode_image(image_path: Path) -> Optional[np.ndarray]:
        """Encode a single image file. Returns the face encoding or None."""
        _require_face_recognition()
        image = face_recognition.load_image_file(str(image_path))
        encodings = face_recognition.face_encodings(image)
        if not encodings:
            return None
        return encodings[0]

    @staticmethod
    def encode_frame(frame: np.ndarray) -> List[np.ndarray]:
        """Encode all faces found in a BGR frame."""
        _require_face_recognition()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return face_recognition.face_encodings(rgb)

    @staticmethod
    def detect_faces(frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect face locations in a BGR frame. Returns (top, right, bottom, left)."""
        _require_face_recognition()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return face_recognition.face_locations(rgb, model=FACE_DETECTION_MODEL)

    # ------------------------------------------------------------------ #
    # Known-face management
    # ------------------------------------------------------------------ #
    def add_known_face(self, encoding: np.ndarray, name: str, person_id: int) -> None:
        self.known_encodings.append(encoding)
        self.known_names.append(name)
        self.known_ids.append(person_id)

    def clear(self) -> None:
        self.known_encodings = []
        self.known_names = []
        self.known_ids = []

    # ------------------------------------------------------------------ #
    # Recognition
    # ------------------------------------------------------------------ #
    def recognize(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """Recognize faces in a frame.

        Returns a list of dicts: {name, person_id, confidence, location}
        where location is (top, right, bottom, left).
        """
        _require_face_recognition()
        face_locations = self.detect_faces(frame)
        face_encodings = self.encode_frame(frame)

        results: List[Dict[str, Any]] = []
        for encoding, location in zip(face_encodings, face_locations):
            match = self._match_encoding(encoding)
            results.append(match)
            # Attach location for drawing
            results[-1]["location"] = location
        return results

    def _match_encoding(self, encoding: np.ndarray) -> Dict[str, Any]:
        if not self.known_encodings:
            return {
                "name": "Unknown",
                "person_id": None,
                "confidence": 0.0,
            }

        distances = face_recognition.face_distance(self.known_encodings, encoding)
        best_index = int(np.argmin(distances))
        best_distance = float(distances[best_index])

        if best_distance <= self.tolerance:
            return {
                "name": self.known_names[best_index],
                "person_id": self.known_ids[best_index],
                "confidence": round(1.0 - best_distance, 4),
            }

        return {
            "name": "Unknown",
            "person_id": None,
            "confidence": round(1.0 - best_distance, 4),
        }

    # ------------------------------------------------------------------ #
    # Drawing helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def draw_results(frame: np.ndarray, results: List[Dict[str, Any]]) -> np.ndarray:
        """Draw bounding boxes and labels on the frame."""
        for res in results:
            top, right, bottom, left = res["location"]
            name = res["name"]
            confidence = res.get("confidence", 0.0)

            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

            label = f"{name} ({confidence:.2f})"
            cv2.rectangle(frame, (left, bottom - 30), (right, bottom), color, cv2.FILLED)
            cv2.putText(
                frame,
                label,
                (left + 6, bottom - 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                1,
            )
        return frame