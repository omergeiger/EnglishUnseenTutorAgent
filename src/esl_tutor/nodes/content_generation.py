"""Content generation nodes: vocabulary scaffolding, passages, and Q&A."""

import json

from langchain_core.messages import HumanMessage

from ..config import get_llm, get_llm_structured
from ..models import AgentState, QAPair
from ..utils import grade_group, target_lexile


def scaffold_vocabulary_node(state: AgentState) -> AgentState:
    """
    Pre-teach 5–8 key vocabulary words the passage will contain.
    ESL-specific: definitions use simpler language than the passage itself.
    """
    student = state["student_model"]
    lexile  = target_lexile(student)
    topic   = student.current_topic
    llm_structured = get_llm_structured()

    prompt = f"""
You are an ESL vocabulary teacher. A grade {student.grade} student (L1: {student.native_language})
is about to read a passage on "{topic}" at approximately {lexile} Lexile.

Identify 6 words likely to appear in that passage that ESL learners at this level find difficult.
Return ONLY valid JSON (no markdown fences):
{{
  "words": [
    {{"word": "...", "definition": "...(grade-appropriate, max 15 words)", "example": "...(short sentence)"}}
  ]
}}
"""
    response = llm_structured.invoke([HumanMessage(content=prompt)])
    try:
        data = json.loads(response.text)
        scaffold = data.get("words", [])
    except json.JSONDecodeError:
        scaffold = []

    return {**state, "vocabulary_scaffold": scaffold}


def generate_passage_node(state: AgentState) -> AgentState:
    """Generate a reading passage aimed at the student's approximate Lexile-style target."""
    student = state["student_model"]
    lexile  = target_lexile(student)
    topic   = student.current_topic
    vocab   = [w["word"] for w in state.get("vocabulary_scaffold", [])]
    llm = get_llm()

    prompt = f"""
You are an expert ESL content writer. Write a short reading passage for:
- Grade: {student.grade}
- Topic: {topic}
- Target Lexile: ~{lexile}
- Incorporate these vocabulary words naturally: {", ".join(vocab)}
- Length: {'80-120' if student.grade <= 3 else '150-250' if student.grade <= 6 else '250-400'} words
- Use clear paragraph structure. Avoid idioms unless the topic is idioms.
- Do NOT include a title or preamble, just the passage.
"""
    response = llm.invoke([HumanMessage(content=prompt)])
    return {
        **state,
        "passage": response.text.strip(),
        "passage_lexile": lexile,
    }


def generate_qa_node(state: AgentState) -> AgentState:
    """
    Generate 4 questions covering multiple skills:
    comprehension, vocabulary-in-context, inference, grammar.
    """
    student = state["student_model"]
    passage = state["passage"]
    group   = grade_group(student.grade)
    llm_structured = get_llm_structured()

    prompt = f"""
You are an ESL assessment designer for grade {student.grade} ({group.value} level).

Passage:
---
{passage}
---

Generate exactly 4 questions, one of each type:
1. comprehension  - literal recall from the text
2. vocabulary_in_context - meaning of a word from the passage
3. inference - requires reading between the lines
4. grammar_pattern - identify or use a grammar structure from the passage

Return ONLY valid JSON:
{{
  "questions": [
    {{
      "question_id": "q1",
      "question_type": "comprehension",
      "question": "...",
      "correct_answer": "...",
      "distractors": ["wrong1", "wrong2", "wrong3"],
      "hint": "..."
    }}
  ]
}}

Keep question language simpler than the passage. Hints should be gentle nudges, not the answer.
"""
    response = llm_structured.invoke([HumanMessage(content=prompt)])
    try:
        data = json.loads(response.text)
        qa_pairs = [QAPair(**q) for q in data.get("questions", [])]
    except (json.JSONDecodeError, Exception):
        qa_pairs = []

    return {**state, "qa_pairs": qa_pairs}
