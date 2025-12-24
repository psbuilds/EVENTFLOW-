from graph.state import EventState

def route_after_idea_selection(state: EventState) -> str:
    if state["idea_approved"]:
        return "fetch_dates"
    return "suggest_event_idea"
