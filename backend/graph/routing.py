from backend.graph.state import EventState
from langgraph.graph import END

#ROUTING AFTER IDEA APPROVAL
'''
IF APPROVED THEN MOVE TO FETCH_DATES NODE
ELSE MOVE BACK TO SUGGEST EVENT IDEA NODE
'''
def route_after_idea_selection(state: EventState) -> str:

    # If waiting for human input → stop graph here
    if state.awaiting_input:
        return END

    if state.idea_approved:
        return "fetch_dates"

    return "suggest_event_idea"



#ROUTING AFTER DATE APPROVAL
'''
IF DATE IS APPROVED MOVE TO PROPOSE COORDINATOR NODE
ELSE MOVE BACK TO PICK DATE NODE (NOT FETCH DATE NODE AS IN FUTURE IT WILL INVOLVE CALENDAR API SO IT MAY BE SLOW)
'''
def route_after_date_approval(state: EventState) -> str:
    # Date approved → move forward
    if state.date_approved:
        return "suggest_coordinators"  # coordinators / writeup node

    # No valid dates left → force manual input
    if state.selected_date is None:
        return "human_approve_date"

    # Date rejected → try next policy date
    return "pick_date_by_policy"


def route_after_coordinator_approval(state: EventState) -> str:
    if state.coordinators_approved:
        return "generate_event_writeup"

    if state.coordinators_exhausted:
        return "human_approve_coordinators"

    return "suggest_coordinators"

def route_after_writeup(state: EventState) -> str:
    if state.writeup_approved:
        return "publish_event"

    if state.writeup is None:
        return "generate_event_writeup"

    return "human_review_writeup"
