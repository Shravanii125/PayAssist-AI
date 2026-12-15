
"""
Build and compile the PayAssist AI LangGraph workflow.

The supervisor chooses one of four specialist agents.
Each agent processes the request and returns its result.
"""

from langgraph.graph import StateGraph, END

from app.graph.state import SupportState
from app.graph.supervisor import supervisor_node

from app.graph.kb_agent import kb_agent_node
from app.graph.ticket_agent import ticket_agent_node
from app.graph.escalation_agent import escalation_agent_node
from app.graph.chitchat_agent import chitchat_agent_node


def route_selector(state: SupportState) -> str:
    """Read the supervisor's decision and select the next node."""

    route = state.get("route")

    if route not in {"kb", "ticket", "escalation", "chitchat"}:
        raise ValueError(f"Invalid agent route: {route}")

    return route


def route_after_kb(state: SupportState) -> str:
    """
    Decide what happens after FAQ retrieval.

    If the KB agent determines that a support ticket is needed,
    forward the request to the ticket agent.
    Otherwise, finish the workflow.
    """

    if state.get("route") == "ticket":
        return "ticket"

    return END


def build_graph():
    """Create, connect, and compile the support workflow."""

    workflow = StateGraph(SupportState)

    # Register the supervisor and specialist agents.
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("kb", kb_agent_node)
    workflow.add_node("ticket", ticket_agent_node)
    workflow.add_node("escalation", escalation_agent_node)
    workflow.add_node("chitchat", chitchat_agent_node)

    # Every customer request starts with the supervisor.
    workflow.set_entry_point("supervisor")

    # Route the supervisor's decision to the correct agent.
    workflow.add_conditional_edges(
        "supervisor",
        route_selector,
        {
            "kb": "kb",
            "ticket": "ticket",
            "escalation": "escalation",
            "chitchat": "chitchat",
        },
    )

    # The KB agent can finish or request ticket creation.
    workflow.add_conditional_edges(
        "kb",
        route_after_kb,
        {
            "ticket": "ticket",
            END: END,
        },
    )

    # Other specialist agents finish their workflows.
    workflow.add_edge("ticket", END)
    workflow.add_edge("escalation", END)
    workflow.add_edge("chitchat", END)

    # Compile the complete graph.
    return workflow.compile()
