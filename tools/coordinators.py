from db.repository import (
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
