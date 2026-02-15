from dataclasses import dataclass, field
from typing import List, Optional,Dict

@dataclass
class EventState:
    ideas: List[str] = field(default_factory=list)
    previous_ideas: List[str] = field(default_factory=list)

    selected_idea: Optional[str] = None
    idea_approved: bool = False

    proposed_dates: List[str] = field(default_factory=list)
    rejected_dates: List[str] = field(default_factory=list)
    selected_date: Optional[str] = None
    date_approved: bool = False

    proposed_coordinators: List[Dict] = field(default_factory=list)
    final_coordinators: List[Dict] = field(default_factory=list)
    coordinators_approved: bool = False
    rejected_coordinator_ids: list[int] = field(default_factory=list)
    coordinators_exhausted: bool = False

    writeup: dict | None = None
    writeup_approved: bool = False
    coordinator_updates_persisted: bool=False

    # Additional state handlers for seperating backend from other layers
    awaiting_input : bool = False
    prompt: dict | None = None
    user_response : str | None = None



