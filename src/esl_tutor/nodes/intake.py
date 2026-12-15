"""Intake node for loading or initializing student models."""

from ..models import AgentState
from ..services import get_db


def intake_node(state: AgentState) -> AgentState:
    """
    Load or initialise the student model.
    In production this would accept form data / OAuth identity.
    """
    student = state["student_model"]
    db = get_db()
    persisted = db.load(student.student_id)
    if persisted:
        student = persisted
        print(f"[intake] Returning student: {student.name}, grade {student.grade}")
    else:
        print(f"[intake] New student: {student.name}")

    return {
        **state,
        "student_model": student,
        "session_turn": 0,
        "curriculum_decision": "advance",
    }
