# graph/state.py
from typing import TypedDict, List, Optional

class EventState(TypedDict):
    ideas: List[str]
    selected_idea: Optional[str]
    idea_approved: bool
    proposed_dates: List[str]
    selected_date: Optional[str]
    date_approved:bool
    coordinators: List[str]
    writeup: Optional[str]
