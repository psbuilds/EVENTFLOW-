from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class EventState:
    ideas: List[str] = field(default_factory=list)

    selected_idea: Optional[str] = None
    idea_approved: bool = False

    proposed_dates: List[str] = field(default_factory=list)
    rejected_dates: List[str] = field(default_factory=list)
    selected_date: Optional[str] = None
    date_approved: bool = False

    coordinators: List[str] = field(default_factory=list)
    writeup: Optional[str] = None
