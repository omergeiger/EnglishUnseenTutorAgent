"""User interaction node for presenting content and collecting answers."""

import random
from typing import Optional

from ..models import AgentState


def build_options(correct_answer: str, distractors: list[str],
                  rng: Optional[random.Random] = None) -> list[str]:
    """Return the multiple-choice options in random order (empty if no distractors)."""
    if not distractors:
        return []
    options = [correct_answer] + list(distractors)
    (rng or random).shuffle(options)
    return options


def resolve_answer(answer: str, options: list[str]) -> str:
    """A single-letter answer to a multiple-choice question becomes the option text."""
    if options and len(answer) == 1 and answer.upper().isalpha():
        idx = ord(answer.upper()) - 65
        if idx < len(options):
            return options[idx]
    return answer


def present_and_collect_node(state: AgentState) -> AgentState:
    """
    ⚠️  STUB FOR UI INTEGRATION

    In a real system this would render UI and wait for student input.
    Here we simulate the interface contract - replace with your frontend hook.

    Production replacements:
    - Web UI (React/Vue) posting answers to REST endpoint
    - Mobile app (Flutter/React Native)
    - Voice interface for early learners
    """
    # Vocabulary is pre-taught: shown before the passage
    if state.get("vocabulary_scaffold"):
        print("\n" + "="*60)
        print("📚  VOCABULARY GUIDE")
        print("="*60)
        for item in state["vocabulary_scaffold"]:
            print(f"  • {item['word']}: {item['definition']}")

    print("\n" + "="*60)
    print("📖  READING PASSAGE")
    print("="*60)
    print(state["passage"])

    print("\n❓  QUESTIONS")
    collected_answers: dict[str, str] = {}
    for i, qa in enumerate(state["qa_pairs"], 1):
        print(f"\nQ{i} [{qa.question_type.value}]: {qa.question}")
        options = build_options(qa.correct_answer, qa.distractors)
        for j, opt in enumerate(options):
            print(f"  {chr(65+j)}) {opt}")
        # ─── STUB: replace with actual UI input collection ───────────────
        answer = input("Your answer: ").strip()
        collected_answers[qa.question_id] = resolve_answer(answer, options)

    return {**state, "student_answers": collected_answers}
