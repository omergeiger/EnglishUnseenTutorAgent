"""Database persistence layer for student models."""

import json
import sqlite3
from datetime import datetime, timezone
from typing import Optional

from ..config import DB_PATH
from ..models import StudentModel


class StudentModelDB:
    """Simple SQLite-backed student model store."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS student_models (
                    student_id TEXT PRIMARY KEY,
                    model_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

    def load(self, student_id: str) -> Optional[StudentModel]:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT model_json FROM student_models WHERE student_id = ?",
                (student_id,)
            ).fetchone()
        if row:
            return StudentModel(**json.loads(row[0]))
        return None

    def save(self, model: StudentModel):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO student_models (student_id, model_json, updated_at) VALUES (?, ?, ?)",
                (model.student_id, model.model_dump_json(), datetime.now(timezone.utc).isoformat())
            )


# Global database instance (singleton pattern)
_db_instance = None


def get_db() -> StudentModelDB:
    """Get the global database instance (lazy initialization)."""
    global _db_instance
    if _db_instance is None:
        _db_instance = StudentModelDB()
    return _db_instance
