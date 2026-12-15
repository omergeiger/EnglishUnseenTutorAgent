"""Tests for Lexile calculation utilities."""

import pytest

from esl_tutor.models import GradeGroup, StudentModel
from esl_tutor.utils import grade_group, target_lexile


class TestTargetLexile:
    """Test target_lexile calculation."""

    def test_grade_5_mid_level(self):
        """Test Grade 5 student at mid reading level."""
        student = StudentModel(
            student_id="test_001",
            name="Test Student",
            grade=5,
            reading_level=0.5
        )
        lexile = target_lexile(student)
        # Grade 5 range is 830-1010, midpoint is 920
        assert lexile == 920

    def test_grade_1_low_level(self):
        """Test Grade 1 student at low reading level."""
        student = StudentModel(
            student_id="test_002",
            name="Test Student",
            grade=1,
            reading_level=0.0
        )
        lexile = target_lexile(student)
        # Grade 1 range is 190-530, 0.0 should give 190
        assert lexile == 190

    def test_grade_12_high_level(self):
        """Test Grade 12 student at high reading level."""
        student = StudentModel(
            student_id="test_003",
            name="Test Student",
            grade=12,
            reading_level=1.0
        )
        lexile = target_lexile(student)
        # Grade 12 range is 1185-1385, 1.0 should give 1385
        assert lexile == 1385

    def test_frustration_signal_reduces_lexile(self):
        """Test that frustration signal reduces Lexile by 100."""
        student = StudentModel(
            student_id="test_004",
            name="Test Student",
            grade=5,
            reading_level=0.5,
            frustration_signal=True
        )
        lexile = target_lexile(student)
        # Grade 5 range is 830-1010, midpoint is 920
        # With frustration: 920 - 100 = 820, but can't go below grade min (830)
        assert lexile == 830

    def test_frustration_signal_respects_floor(self):
        """Test that frustration signal doesn't go below grade minimum."""
        student = StudentModel(
            student_id="test_005",
            name="Test Student",
            grade=1,
            reading_level=0.1,
            frustration_signal=True
        )
        lexile = target_lexile(student)
        # Grade 1 minimum is 190, should not go below
        assert lexile >= 190


class TestGradeGroup:
    """Test grade_group classification."""

    def test_primary_grades(self):
        """Test grades 1-3 map to PRIMARY."""
        assert grade_group(1) == GradeGroup.PRIMARY
        assert grade_group(2) == GradeGroup.PRIMARY
        assert grade_group(3) == GradeGroup.PRIMARY

    def test_elementary_grades(self):
        """Test grades 4-6 map to ELEMENTARY."""
        assert grade_group(4) == GradeGroup.ELEMENTARY
        assert grade_group(5) == GradeGroup.ELEMENTARY
        assert grade_group(6) == GradeGroup.ELEMENTARY

    def test_middle_grades(self):
        """Test grades 7-9 map to MIDDLE."""
        assert grade_group(7) == GradeGroup.MIDDLE
        assert grade_group(8) == GradeGroup.MIDDLE
        assert grade_group(9) == GradeGroup.MIDDLE

    def test_high_grades(self):
        """Test grades 10-12 map to HIGH."""
        assert grade_group(10) == GradeGroup.HIGH
        assert grade_group(11) == GradeGroup.HIGH
        assert grade_group(12) == GradeGroup.HIGH
