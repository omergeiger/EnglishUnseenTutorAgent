"""Enumeration types for the ESL tutor domain."""

from enum import Enum


class GradeGroup(str, Enum):
    PRIMARY    = "primary"      # Grades 1-3
    ELEMENTARY = "elementary"   # Grades 4-6
    MIDDLE     = "middle"       # Grades 7-9
    HIGH       = "high"         # Grades 10-12


class QuestionType(str, Enum):
    COMPREHENSION = "comprehension"
    VOCABULARY    = "vocabulary_in_context"
    INFERENCE     = "inference"
    GRAMMAR       = "grammar_pattern"
