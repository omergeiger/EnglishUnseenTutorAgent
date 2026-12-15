"""Tests for domain models."""

import json

from esl_tutor.models import AssessmentResult, QAPair, QuestionType, StudentModel


class TestStudentModel:
    """Test StudentModel validation and behavior."""

    def test_create_minimal_student(self):
        """Test creating student with minimal required fields."""
        student = StudentModel(
            student_id="stu_test",
            name="Test Student",
            grade=5
        )
        assert student.student_id == "stu_test"
        assert student.name == "Test Student"
        assert student.grade == 5
        assert student.reading_level == 0.5  # default
        assert student.current_topic == "daily life"  # default

    def test_student_serialization(self):
        """Test that student model can be serialized to JSON."""
        student = StudentModel(
            student_id="stu_test",
            name="Test Student",
            grade=7,
            native_language="Mandarin"
        )
        json_str = student.model_dump_json()  # Pydantic v2 method
        data = json.loads(json_str)
        assert data["student_id"] == "stu_test"
        assert data["grade"] == 7
        assert data["native_language"] == "Mandarin"

    def test_student_topics_completed(self):
        """Test topics_completed list management."""
        student = StudentModel(
            student_id="stu_test",
            name="Test Student",
            grade=5,
            topics_completed=["daily life", "family and home"]
        )
        assert len(student.topics_completed) == 2
        assert "daily life" in student.topics_completed


class TestQAPair:
    """Test QAPair model."""

    def test_create_qa_pair(self):
        """Test creating a Q&A pair."""
        qa = QAPair(
            question_id="q1",
            question_type=QuestionType.COMPREHENSION,
            question="What is the main idea?",
            correct_answer="The main idea is...",
            distractors=["Wrong 1", "Wrong 2"]
        )
        assert qa.question_id == "q1"
        assert qa.question_type == QuestionType.COMPREHENSION
        assert len(qa.distractors) == 2


class TestAssessmentResult:
    """Test AssessmentResult model."""

    def test_create_assessment_result(self):
        """Test creating an assessment result."""
        result = AssessmentResult(
            question_id="q1",
            student_answer="The main idea is education",
            is_correct=True,
            score=1.0,
            explanation="Excellent answer!",
            lexile_feedback=700
        )
        assert result.is_correct is True
        assert result.score == 1.0
        assert result.lexile_feedback == 700
