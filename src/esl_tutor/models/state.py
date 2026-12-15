"""LangGraph state definition for the agent."""

from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph.message import add_messages

from .domain import AssessmentResult, QAPair, StudentModel


class AgentState(TypedDict):
    # Identity
    student_model: StudentModel

    # Content generated this session
    passage: str
    passage_lexile: int
    vocabulary_scaffold: list[dict]          # [{"word": ..., "definition": ...}]
    qa_pairs: list[QAPair]

    # Student interaction
    student_answers: dict[str, str]          # question_id → raw answer
    assessment_results: list[AssessmentResult]

    # Routing
    curriculum_decision: str                 # "repeat" | "advance" | "remediate" | "end"
    session_turn: int
    max_turns: int

    # Message log (for the LLM conversation context)
    messages: Annotated[list, add_messages]
