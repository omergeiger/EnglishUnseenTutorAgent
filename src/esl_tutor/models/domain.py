"""Domain models for student profiles, questions, and assessment results."""

from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field

from .enums import QuestionType


class StudentModel(BaseModel):
    """Persistent representation of a single student's learning state."""
    student_id: str
    name: str
    grade: int                          # 1–12
    native_language: str = "unknown"

    # Adaptive metrics (0.0 – 1.0 scale)
    reading_level: float = 0.5          # within-grade Lexile percentile
    vocabulary_score: float = 0.5
    grammar_score: float = 0.5
    comprehension_score: float = 0.5
    inference_score: float = 0.5

    # Session counters
    sessions_completed: int = 0
    consecutive_correct: int = 0
    consecutive_incorrect: int = 0
    frustration_signal: bool = False    # triggers easier content

    # Curriculum
    current_topic: str = "daily life"
    topics_completed: list[str] = Field(default_factory=list)
    preferred_question_types: list[QuestionType] = Field(default_factory=list)

    last_updated: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class QAPair(BaseModel):
    question_id: str
    question_type: QuestionType
    question: str
    correct_answer: str
    distractors: list[str] = Field(default_factory=list)   # for MCQ
    hint: Optional[str] = None


class AssessmentResult(BaseModel):
    question_id: str
    student_answer: str
    is_correct: bool
    score: float          # 0.0–1.0 partial credit
    explanation: str      # formative feedback
    lexile_feedback: int  # feedback text Lexile level (lower than passage)
