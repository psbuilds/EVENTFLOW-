from langgraph.graph import StateGraph, END

from graph.state import EventState
from graph.nodes import (
    suggest_event_idea,
    human_approve_idea,
    fetch_dates
)
from graph.routing import route_after_idea_selection

def build_graph():
    graph = StateGraph(EventState)

    # Register nodes
    graph.add_node("suggest_event_idea", suggest_event_idea)
    graph.add_node("human_approve_idea", human_approve_idea)
    graph.add_node("fetch_dates", fetch_dates)

    # Entry point
    graph.set_entry_point("suggest_event_idea")

    # Flow
    graph.add_edge("suggest_event_idea", "human_approve_idea")

    graph.add_conditional_edges(
        "human_approve_idea",
        route_after_idea_selection
    )

    graph.add_edge("fetch_dates", END)

    return graph.compile()
