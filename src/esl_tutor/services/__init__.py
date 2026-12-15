"""Service layer for persistence and external integrations."""

from .persistence import StudentModelDB, get_db

__all__ = [
    "StudentModelDB",
    "get_db",
]
