from typing import List,Dict
from backend.db.models import Coordinator
from backend.db.init_db import Session

from backend.db.repository import (
    get_least_used_coordinators,
    get_least_used_coordinators_excluding
)

def fetch_candidate_coordinators(
    excluded_ids: list[int] | None = None,
    limit: int = 2
):
    if excluded_ids:
        return get_least_used_coordinators_excluding(
            excluded_ids=excluded_ids,
            limit=limit
        )

    return get_least_used_coordinators(limit)


#HELPER FUNCTIONN FOR SMARTER PARSING IN HUMAN INPUT FOR SELECTING COORDINATORS
def reconstruct_names_from_tokens(input_str: str, known_names: list[str]):
    """
    Attempts to reconstruct full coordinator names from space-separated tokens
    using known coordinator names as ground truth.

    Returns:
        list[str] if reconstruction succeeds
        None if input is ambiguous or invalid
    """
    tokens = input_str.split()
    result = []
    i = 0

    while i < len(tokens):
        matched = False

        # Try longest possible match first
        for j in range(len(tokens), i, -1):
            candidate = " ".join(tokens[i:j])
            if candidate in known_names:
                result.append(candidate)
                i = j
                matched = True
                break

        if not matched:
            return None  # ambiguous input

    return result


#Function for Incrementing evnets conducted after corrdinators are selected and event is confirmed.
def increment_events_conducted(final_coordinators: List[Dict])->None:
    """
    Increment events_conducted for the given coordinators.
    This function is intentionally side-effect-only.
    """
    db=Session()

    try:
        for c in final_coordinators:
            coordinator=db.get(Coordinator,c["id"])
            if coordinator:
                coordinator.events_conducted+=1
        db.commit()
    finally:
        db.close()


