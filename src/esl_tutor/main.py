"""Main entry point for the ESL tutor agent."""

import argparse
import sys
from typing import Optional

from .config.settings import ProviderSetupError, check_provider_ready, configure_provider
from .graph import build_graph
from .models import AgentState, StudentModel


def run_session(
    student_id: str,
    name: str,
    grade: int,
    native_language: str = "Hebrew",
    starting_topic: str = "daily life",
    max_turns: int = 3,
    provider: str = "anthropic",
    ollama_model: Optional[str] = None,
):
    """
    Initialise a session and invoke the compiled graph.
    Replace `student_answers` collection with your frontend/API layer.

    Args:
        student_id: Unique identifier for the student
        name: Student's name
        grade: Grade level (1-12)
        native_language: Student's native language
        starting_topic: Initial curriculum topic
        max_turns: Maximum number of passage rounds per session. Only takes
            effect when in-session routing (curriculum_router) is enabled in
            graph/builder.py; it is disabled for now, so a session is one round.
        provider: LLM provider, "anthropic" (default) or "ollama"
        ollama_model: Ollama model name; ignored unless provider is "ollama"

    Returns:
        Final AgentState after session completion
    """
    configure_provider(provider, ollama_model=ollama_model)
    check_provider_ready()

    initial_student = StudentModel(
        student_id=student_id,
        name=name,
        grade=grade,
        native_language=native_language,
        current_topic=starting_topic,
    )

    initial_state: AgentState = {
        "student_model":       initial_student,
        "passage":             "",
        "passage_lexile":      0,
        "vocabulary_scaffold": [],
        "qa_pairs":            [],
        "student_answers":     {},
        "assessment_results":  [],
        "curriculum_decision": "advance",
        "session_turn":        0,
        "max_turns":           max_turns,
        "messages":            [],
    }

    graph = build_graph()
    final_state = graph.invoke(initial_state)
    return final_state


def main():
    """CLI entry point for the ESL tutor agent."""
    parser = argparse.ArgumentParser(
        description="ESL Educational NLP Agent - Adaptive tutoring system"
    )
    parser.add_argument(
        "--student-id",
        type=str,
        default="stu_001",
        help="Unique student identifier (default: stu_001)"
    )
    parser.add_argument(
        "--name",
        type=str,
        default="Gilli",
        help="Student's name (default: Gilli)"
    )
    parser.add_argument(
        "--grade",
        type=int,
        default=7,
        help="Grade level 1-12 (default: 7)"
    )
    parser.add_argument(
        "--native-language",
        type=str,
        default="Hebrew",
        help="Student's native language (default: Hebrew)"
    )
    parser.add_argument(
        "--topic",
        type=str,
        default="daily life",
        help="Starting topic (default: daily life)"
    )
    parser.add_argument(
        "--provider",
        type=str,
        choices=["anthropic", "ollama"],
        default="anthropic",
        help="LLM provider to use (default: anthropic)"
    )
    parser.add_argument(
        "--ollama-model",
        type=str,
        default=None,
        help="Ollama model name (default: OLLAMA_MODEL or qwen3-coder:30b). Only used with --provider ollama"
    )

    args = parser.parse_args()

    # Validate grade
    if args.grade < 1 or args.grade > 12:
        print("Error: Grade must be between 1 and 12", file=sys.stderr)
        sys.exit(1)

    try:
        run_session(
            student_id=args.student_id,
            name=args.name,
            grade=args.grade,
            native_language=args.native_language,
            starting_topic=args.topic,
            provider=args.provider,
            ollama_model=args.ollama_model,
        )
    except ProviderSetupError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
