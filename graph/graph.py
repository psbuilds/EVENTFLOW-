from langgraph.graph import StateGraph, END

from graph.state import EventState
from graph.nodes import (
    suggest_event_idea,
    human_approve_idea,
    fetch_dates,
    pick_date_by_policy,
    human_approve_date,
)
from graph.routing import (
    route_after_idea_selection,
    route_after_date_approval,
)


def build_graph():
    graph = StateGraph(EventState)

    # --------------------
    # Nodes
    # --------------------
    graph.add_node("suggest_event_idea", suggest_event_idea)
    graph.add_node("human_approve_idea", human_approve_idea)
    graph.add_node("fetch_dates", fetch_dates)
    graph.add_node("pick_date_by_policy", pick_date_by_policy)
    graph.add_node("human_approve_date", human_approve_date)

    # --------------------
    # Entry point
    # --------------------
    graph.set_entry_point("suggest_event_idea")

    # --------------------
    # Idea flow
    # --------------------
    graph.add_edge("suggest_event_idea", "human_approve_idea")

    graph.add_conditional_edges(
        "human_approve_idea",
        route_after_idea_selection,
        {
            "fetch_dates": "fetch_dates",
            "suggest_event_idea": "suggest_event_idea",
            END: END,
        }
    )

    # --------------------
    # Date flow
    # --------------------
    graph.add_edge("fetch_dates", "pick_date_by_policy")
    graph.add_edge("pick_date_by_policy", "human_approve_date")

    graph.add_conditional_edges(
        "human_approve_date",
        route_after_date_approval,
        {
            "pick_date_by_policy": "pick_date_by_policy",
            "human_approve_date": "human_approve_date",
            "next_step": END,   # temporary end
        }
    )

    return graph.compile()
