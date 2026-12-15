"""Assessment and feedback nodes for grading student responses."""

import json

from langchain_core.messages import HumanMessage

from ..config import get_llm_structured
from ..models import AgentState, AssessmentResult
from ..utils import target_lexile


def assess_answers_node(state: AgentState) -> AgentState:
    """
    Use the LLM as a flexible evaluator - handles synonyms, partial credit,
    and ESL-tolerant spelling (configurable strictness).
    """
    student  = state["student_model"]
    qa_pairs = {qa.question_id: qa for qa in state["qa_pairs"]}
    answers  = state["student_answers"]
    llm_structured = get_llm_structured()

    assessments: list[AssessmentResult] = []
    feedback_lexile = max(200, target_lexile(student) - 150)   # simpler than passage

    for qid, student_answer in answers.items():
        qa = qa_pairs.get(qid)
        if not qa:
            continue

        prompt = f"""
You are an ESL teacher grading a grade {student.grade} student's answer.
Be lenient on spelling but assess comprehension accurately.

Question: {qa.question}
Correct answer: {qa.correct_answer}
Student answered: {student_answer}

Return ONLY valid JSON:
{{
  "is_correct": true/false,
  "score": 0.0-1.0,
  "explanation": "1-2 sentences of formative feedback, written at ~{feedback_lexile} Lexile.
                  Speak to the student directly as "you". If wrong, gently explain why
                  and point to the text."
}}
"""
        resp = llm_structured.invoke([HumanMessage(content=prompt)])
        try:
            data = json.loads(resp.text)
            result = AssessmentResult(
                question_id=qid,
                student_answer=student_answer,
                is_correct=data["is_correct"],
                score=data["score"],
                explanation=data["explanation"],
                lexile_feedback=feedback_lexile,
            )
        except Exception:
            result = AssessmentResult(
                question_id=qid,
                student_answer=student_answer,
                is_correct=False,
                score=0.0,
                explanation="Could not evaluate this answer. Please try again.",
                lexile_feedback=feedback_lexile,
            )
        assessments.append(result)

    return {**state, "assessment_results": assessments}


def give_feedback_node(state: AgentState) -> AgentState:
    """Present formative feedback per question + overall session summary."""
    results = state["assessment_results"]
    qa_map  = {qa.question_id: qa for qa in state["qa_pairs"]}

    print("\n" + "="*60)
    print("✅  FEEDBACK")
    print("="*60)

    total_score = 0.0
    for res in results:
        qa = qa_map.get(res.question_id)
        status = "✓ Correct" if res.is_correct else "✗ Incorrect"
        if 0.0 < res.score < 1.0:
            status += f" (partial credit {res.score:.1f})"
        print(f"\n{status}  [{qa.question_type.value if qa else ''}]")
        print(f"  {res.explanation}")
        if not res.is_correct and qa:
            print(f"  Correct answer: {qa.correct_answer}")
        total_score += res.score

    pct = (total_score / max(len(results), 1)) * 100
    print(f"\n📊  Session score: {pct:.0f}%")

    return state
