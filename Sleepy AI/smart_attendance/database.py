"""Database layer for the Smart Attendance System (SQLite)."""

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any

from smart_attendance.config import ATTENDANCE_DB, ensure_dirs


class AttendanceDB:
    """SQLite-backed attendance database."""

    def __init__(self, db_path: Path = ATTENDANCE_DB):
        ensure_dirs()
        self.db_path = str(db_path)
        self._init_schema()

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def _init_schema(self) -> None:
        """Create tables if they do not exist."""
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS people (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT,
                    role TEXT DEFAULT 'student',
                    student_id TEXT UNIQUE,
                    face_encoding_path TEXT,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    active INTEGER NOT NULL DEFAULT 1
                );

                CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    person_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    date TEXT NOT NULL,
                    time TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'present',
                    method TEXT NOT NULL DEFAULT 'face',
                    FOREIGN KEY (person_id) REFERENCES people(id)
                );

                CREATE INDEX IF NOT EXISTS idx_attendance_date
                    ON attendance(date);
                CREATE INDEX IF NOT EXISTS idx_attendance_person
                    ON attendance(person_id);
                CREATE INDEX IF NOT EXISTS idx_people_student_id
                    ON people(student_id);
                """
            )
            conn.commit()

    # ------------------------------------------------------------------ #
    # People / enrollment
    # ------------------------------------------------------------------ #
    def add_person(
        self,
        name: str,
        email: str = "",
        role: str = "student",
        student_id: str = "",
        face_encoding_path: str = "",
    ) -> int:
        """Insert a new person and return their row id."""
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO people (name, email, role, student_id, face_encoding_path)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, email, role, student_id, face_encoding_path),
            )
            conn.commit()
            return cur.lastrowid

    def get_person(self, person_id: int) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM people WHERE id = ? AND active = 1", (person_id,)
            ).fetchone()
            return dict(row) if row else None

    def get_person_by_student_id(self, student_id: str) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM people WHERE student_id = ? AND active = 1",
                (student_id,),
            ).fetchone()
            return dict(row) if row else None

    def list_people(self, active_only: bool = True) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            if active_only:
                rows = conn.execute(
                    "SELECT * FROM people WHERE active = 1 ORDER BY name"
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM people ORDER BY name"
                ).fetchall()
            return [dict(r) for r in rows]

    def update_person(self, person_id: int, **fields) -> bool:
        if not fields:
            return False
        cols = ", ".join(f"{k} = ?" for k in fields)
        vals = list(fields.values()) + [person_id]
        with self._connect() as conn:
            cur = conn.execute(
                f"UPDATE people SET {cols} WHERE id = ?", vals
            )
            conn.commit()
            return cur.rowcount > 0

    def deactivate_person(self, person_id: int) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE people SET active = 0 WHERE id = ?", (person_id,)
            )
            conn.commit()
            return cur.rowcount > 0

    # ------------------------------------------------------------------ #
    # Attendance
    # ------------------------------------------------------------------ #
    def mark_attendance(
        self,
        person_id: int,
        name: str,
        status: str = "present",
        method: str = "face",
        check_time: Optional[datetime] = None,
    ) -> int:
        """Record an attendance entry. Returns the new row id."""
        if check_time is None:
            check_time = datetime.now()
        date_str = check_time.strftime("%Y-%m-%d")
        time_str = check_time.strftime("%H:%M:%S")
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO attendance (person_id, name, date, time, status, method)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (person_id, name, date_str, time_str, status, method),
            )
            conn.commit()
            return cur.lastrowid

    def has_recent_attendance(
        self, person_id: int, minutes: int = 30
    ) -> bool:
        """Return True if the person has an attendance record within the last N minutes."""
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT 1 FROM attendance
                WHERE person_id = ?
                  AND datetime(date || ' ' || time) >= datetime('now', ? || ' minutes')
                LIMIT 1
                """,
                (person_id, f"-{minutes}"),
            ).fetchone()
            return row is not None

    def get_attendance(
        self,
        date: Optional[str] = None,
        person_id: Optional[int] = None,
        status: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        query = "SELECT * FROM attendance WHERE 1=1"
        params: List[Any] = []
        if date:
            query += " AND date = ?"
            params.append(date)
        if person_id is not None:
            query += " AND person_id = ?"
            params.append(person_id)
        if status:
            query += " AND status = ?"
            params.append(status)
        query += " ORDER BY date DESC, time DESC"
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def get_attendance_summary(
        self, date: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Summary per person for a given date (or all dates)."""
        query = """
            SELECT p.id, p.name, p.student_id, p.role,
                   COUNT(a.id) AS total_marks,
                   MAX(a.time) AS last_time,
                   MAX(a.status) AS last_status
            FROM people p
            LEFT JOIN attendance a ON a.person_id = p.id
        """
        params: List[Any] = []
        if date:
            query += " WHERE a.date = ?"
            params.append(date)
        query += " GROUP BY p.id ORDER BY p.name"
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def close(self) -> None:
        """Placeholder for API symmetry (connections are per-call)."""
        pass