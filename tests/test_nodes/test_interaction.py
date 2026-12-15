"""Tests for the terminal interaction node (no LLM, no network)."""

import random

from esl_tutor.models import QAPair, QuestionType
from esl_tutor.nodes.interaction import (
    build_options,
    present_and_collect_node,
    resolve_answer,
)


def test_build_options_contains_all_choices_once():
    opts = build_options("right", ["w1", "w2", "w3"], rng=random.Random(1))
    assert sorted(opts) == sorted(["right", "w1", "w2", "w3"])


def test_build_options_does_not_always_put_correct_first():
    rng = random.Random(0)
    positions = {build_options("right", ["w1", "w2", "w3"], rng=rng).index("right")
                 for _ in range(50)}
    assert len(positions) > 1


def test_build_options_empty_without_distractors():
    assert build_options("free text", []) == []


def test_resolve_answer_maps_letters_case_insensitive():
    opts = ["w1", "right", "w2", "w3"]
    assert resolve_answer("b", opts) == "right"
    assert resolve_answer("B", opts) == "right"


def test_resolve_answer_keeps_text_and_out_of_range_letters():
    opts = ["w1", "right"]
    assert resolve_answer("right", opts) == "right"
    assert resolve_answer("Z", opts) == "Z"
    assert resolve_answer("A", []) == "A"


def test_node_grades_letter_against_shown_order(monkeypatch, capsys):
    qa = QAPair(question_id="q1", question_type=QuestionType.COMPREHENSION,
                question="Who?", correct_answer="Maya",
                distractors=["Tom", "Ben", "Lea"])
    state = {"passage": "Maya went home.", "qa_pairs": [qa],
             "vocabulary_scaffold": [{"word": "home", "definition": "where you live"}]}

    def pick_correct(_prompt=""):
        out = capsys.readouterr().out
        line = next(l for l in out.splitlines() if l.strip().endswith(") Maya"))
        return line.strip()[0]

    monkeypatch.setattr("builtins.input", pick_correct)
    result = present_and_collect_node(state)
    assert result["student_answers"] == {"q1": "Maya"}


def test_vocabulary_is_shown_before_passage(monkeypatch, capsys):
    state = {"passage": "PASSAGE_TEXT", "qa_pairs": [],
             "vocabulary_scaffold": [{"word": "home", "definition": "where you live"}]}
    present_and_collect_node(state)
    out = capsys.readouterr().out
    assert out.index("VOCABULARY GUIDE") < out.index("PASSAGE_TEXT")
