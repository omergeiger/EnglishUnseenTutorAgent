"""Lexile calculation utilities."""

from ..models import GradeGroup, StudentModel

# Grade to approximate Lexile-style text range.
# Source: the per-grade text ranges published by MetaMetrics (lexile.com),
# which split the Common Core Appendix A grade-band ranges by grade.
# Used only as a prompt target; this project is not affiliated with MetaMetrics.
GRADE_LEXILE: dict[int, tuple[int, int]] = {
    1:  (190,  530),   2:  (420,  650),   3:  (520,  820),
    4:  (740,  940),   5:  (830, 1010),   6:  (925, 1070),
    7:  (970, 1120),   8: (1010, 1185),   9: (1050, 1260),
    10: (1080, 1335),  11: (1185, 1385),  12: (1185, 1385),
}


def target_lexile(student: StudentModel) -> int:
    """
    Calculate target Lexile level for a student based on grade and reading level.

    Args:
        student: Student model with grade and reading_level

    Returns:
        Target Lexile level (int)
    """
    lo, hi = GRADE_LEXILE[student.grade]
    base = lo + int((hi - lo) * student.reading_level)
    if student.frustration_signal:
        base = max(lo, base - 100)
    return base


def grade_group(grade: int) -> GradeGroup:
    """
    Map grade number to grade group category.

    Args:
        grade: Grade level (1-12)

    Returns:
        GradeGroup enum value
    """
    if grade <= 3:
        return GradeGroup.PRIMARY
    if grade <= 6:
        return GradeGroup.ELEMENTARY
    if grade <= 9:
        return GradeGroup.MIDDLE
    return GradeGroup.HIGH
