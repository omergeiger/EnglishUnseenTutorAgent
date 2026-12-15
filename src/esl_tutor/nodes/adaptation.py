"""Adaptive nodes for updating student model and curriculum routing."""

from datetime import datetime, timezone

from ..config import TOPIC_SEQUENCE
from ..models import AgentState, QuestionType
from ..services import get_db


def update_student_model_node(state: AgentState) -> AgentState:
    """
    Update the multi-dimensional student model based on performance.
    Uses a simple exponential moving average (EMA) - swap for a Bayesian
    knowledge tracer (BKT) or IRT model in production.
    """
    student = state["student_model"]
    results = state["assessment_results"]
    qa_map  = {qa.question_id: qa for qa in state["qa_pairs"]}

    alpha = 0.3   # EMA learning rate

    # Map question types → student model fields
    type_to_field: dict[QuestionType, str] = {
        QuestionType.COMPREHENSION: "comprehension_score",
        QuestionType.VOCABULARY:    "vocabulary_score",
        QuestionType.INFERENCE:     "inference_score",
        QuestionType.GRAMMAR:       "grammar_score",
    }

    scores_by_type: dict[str, list[float]] = {}
    for res in results:
        qa = qa_map.get(res.question_id)
        if qa:
            scores_by_type.setdefault(qa.question_type, []).append(res.score)

    for qtype, scores in scores_by_type.items():
        field = type_to_field.get(qtype)
        if field:
            avg = sum(scores) / len(scores)
            current = getattr(student, field)
            setattr(student, field, round(current * (1 - alpha) + avg * alpha, 3))

    # Overall reading level = weighted average of sub-skills
    student.reading_level = round(
        0.3 * student.comprehension_score +
        0.25 * student.vocabulary_score   +
        0.25 * student.inference_score    +
        0.2  * student.grammar_score, 3
    )

    # Frustration / confidence detection
    session_avg = sum(r.score for r in results) / max(len(results), 1)
    if session_avg < 0.4:
        student.consecutive_incorrect += 1
        student.consecutive_correct = 0
        student.frustration_signal = student.consecutive_incorrect >= 2
    else:
        student.consecutive_correct += 1
        student.consecutive_incorrect = 0
        student.frustration_signal = False

    student.sessions_completed += 1
    student.last_updated = datetime.now(timezone.utc).isoformat()

    db = get_db()
    db.save(student)
    print(f"\n[model] Updated - reading_level: {student.reading_level:.2f}, "
          f"frustration: {student.frustration_signal}")

    return {**state, "student_model": student}


def curriculum_router_node(state: AgentState) -> AgentState:
    """
    Decide the next action:
      • remediate  - score < 50%, same topic, easier passage
      • repeat     - 50-70%, same topic, similar difficulty
      • advance    - > 70%, move to next topic or raise difficulty
      • end        - max turns reached
    """
    student    = state["student_model"]
    results    = state["assessment_results"]
    turn       = state["session_turn"] + 1
    max_turns  = state["max_turns"]

    if turn >= max_turns:
        decision = "end"
    else:
        avg_score = sum(r.score for r in results) / max(len(results), 1)
        if avg_score >= 0.70:
            # Advance to next topic
            current_idx = TOPIC_SEQUENCE.index(student.current_topic) \
                          if student.current_topic in TOPIC_SEQUENCE else 0
            next_idx = min(current_idx + 1, len(TOPIC_SEQUENCE) - 1)
            student.topics_completed.append(student.current_topic)
            student.current_topic = TOPIC_SEQUENCE[next_idx]
            decision = "advance"
            print(f"[curriculum] Advancing → {student.current_topic}")
        elif avg_score >= 0.50:
            decision = "repeat"
            print(f"[curriculum] Repeating topic: {student.current_topic}")
        else:
            decision = "remediate"
            print(f"[curriculum] Remediating: {student.current_topic}")

    return {
        **state,
        "student_model": student,
        "curriculum_decision": decision,
        "session_turn": turn,
    }


def route_decision(state: AgentState) -> str:
    """Conditional edge function consumed by LangGraph."""
    return state["curriculum_decision"]


def end_session_node(state: AgentState) -> AgentState:
    student = state["student_model"]
    print("\n" + "="*60)
    print(f"🎓  Session complete!  Sessions so far: {student.sessions_completed}")
    print(f"    Reading level: {student.reading_level:.0%}")
    print(f"    Current topic: {student.current_topic}")
    print("="*60)
    return state
