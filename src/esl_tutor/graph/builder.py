"""LangGraph state graph builder."""

from langgraph.graph import END, START, StateGraph

from ..models import AgentState
from ..nodes import (
    assess_answers_node,
    curriculum_router_node,
    end_session_node,
    generate_passage_node,
    generate_qa_node,
    give_feedback_node,
    intake_node,
    present_and_collect_node,
    route_decision,
    scaffold_vocabulary_node,
    update_student_model_node,
)


def build_graph() -> StateGraph:
    """
    Build and compile the ESL tutor LangGraph state machine.

    Returns:
        Compiled StateGraph ready for invocation
    """
    g = StateGraph(AgentState)

    # Register nodes
    g.add_node("intake",               intake_node)
    g.add_node("scaffold_vocabulary",  scaffold_vocabulary_node)
    g.add_node("generate_passage",     generate_passage_node)
    g.add_node("generate_qa",          generate_qa_node)
    g.add_node("present_and_collect",  present_and_collect_node)
    g.add_node("assess_answers",       assess_answers_node)
    g.add_node("give_feedback",        give_feedback_node)
    g.add_node("update_student_model", update_student_model_node)
    g.add_node("curriculum_router",    curriculum_router_node)
    g.add_node("end_session",          end_session_node)

    # Linear edges
    g.add_edge(START,                  "intake")
    g.add_edge("intake",               "scaffold_vocabulary")
    g.add_edge("scaffold_vocabulary",  "generate_passage")
    g.add_edge("generate_passage",     "generate_qa")
    g.add_edge("generate_qa",          "present_and_collect")
    g.add_edge("present_and_collect",  "assess_answers")
    g.add_edge("assess_answers",       "give_feedback")
    g.add_edge("give_feedback",        "update_student_model")
    # g.add_edge("update_student_model", "curriculum_router")
    g.add_edge("end_session",          END)

    # In-session routing is disabled for now: one round per session, then end.
    # Difficulty still adapts between sessions through the saved student model.
    # To re-enable, restore the two commented-out blocks around this line.
    g.add_edge("update_student_model", "end_session")

    # full flow : Conditional routing from curriculum_router
    # g.add_conditional_edges(
    #     "curriculum_router",
    #     route_decision,
    #     {
    #         "advance":   "scaffold_vocabulary",   # new topic, fresh scaffold
    #         "repeat":    "generate_passage",       # same topic, same vocab
    #         "remediate": "scaffold_vocabulary",   # same topic, re-scaffold simpler
    #         "end":       "end_session",
    #     }
    # )

    return g.compile()
