from langgraph.graph import StateGraph, END

from backend.graph.state import EventState
from backend.graph.nodes import (
    suggest_event_idea,
    human_approve_idea,
    fetch_dates,
    pick_date_by_policy,
    human_approve_date,
    suggest_coordinators,
    human_approve_coordinators,
    generate_event_writeup,
    human_review_writeup,
    publish_event_to_calendar,
    persist_coordinator_updates
)
from backend.graph.routing import (
    route_after_idea_selection,
    route_after_date_approval,
    route_after_coordinator_approval,
    route_after_writeup
)


def build_graph():
    graph = StateGraph(EventState)

    #ADDING ALL NODES
    graph.add_node("suggest_event_idea", suggest_event_idea)
    graph.add_node("human_approve_idea", human_approve_idea)
    graph.add_node("fetch_dates", fetch_dates)
    graph.add_node("pick_date_by_policy", pick_date_by_policy)
    graph.add_node("human_approve_date", human_approve_date)
    graph.add_node("suggest_coordinators", suggest_coordinators)
    graph.add_node("human_approve_coordinators", human_approve_coordinators)
    graph.add_node("generate_event_writeup", generate_event_writeup)
    graph.add_node("human_review_writeup", human_review_writeup)
    graph.add_node("publish_event", publish_event_to_calendar)
    graph.add_node("persist_coordinator_updates",persist_coordinator_updates)




    #ENTRY POINT
    graph.set_entry_point("suggest_event_idea")

    #IDEA FLOW
    graph.add_edge("suggest_event_idea", "human_approve_idea")

    graph.add_conditional_edges(
        "human_approve_idea",
        route_after_idea_selection,
        {
            "fetch_dates": "fetch_dates",
            "suggest_event_idea": "suggest_event_idea",
            END: END
            
        }
    )

    #DATE FLOW
    graph.add_edge("fetch_dates", "pick_date_by_policy")
    graph.add_edge("pick_date_by_policy", "human_approve_date")

    graph.add_conditional_edges(
        "human_approve_date",
        route_after_date_approval,
        {
            "pick_date_by_policy": "pick_date_by_policy",
            "human_approve_date": "human_approve_date",
            "suggest_coordinators": "suggest_coordinators",
        }
    )

    # COORDINATOR FLOW 
    graph.add_edge("suggest_coordinators", "human_approve_coordinators")

    graph.add_conditional_edges(
    "human_approve_coordinators",
    route_after_coordinator_approval,
    {
        "suggest_coordinators": "suggest_coordinators",
        "generate_event_writeup": "generate_event_writeup",
    }
    )

    #WRITE-UP FLOW
    graph.add_edge("generate_event_writeup", "human_review_writeup")

    graph.add_conditional_edges(
    "human_review_writeup",
    route_after_writeup,
    {
        "publish_event": "publish_event",
        "human_review_writeup": "human_review_writeup",
    }
)
    graph.add_edge("publish_event","persist_coordinator_updates")     #Coordinator no:of events conducted updated
    graph.add_edge("persist_coordinator_updates",END)                 #Final End State 


    return graph.compile()
