from datetime import datetime

from graph.state import EventState
from tools.calendar import get_available_dates
from config.llm import get_llm
from config.settings import EVENT_DAY_PREFERENCE
from tools.coordinators import fetch_candidate_coordinators,reconstruct_names_from_tokens

from db.repository import get_coordinators_by_names

import re  # for smarter parsing

#SUGGEST IDEA NODE

def suggest_event_idea(state: EventState):
    llm = get_llm()
    prompt = (
        "You are organizing a CSI college technical event.\n"
        "Generate exactly 5 distinct event ideas.\n"
        "Return them as a numbered list (1 to 5).\n"
        "Generate a one line description for each idea."
    )
    response = llm.invoke(prompt)

    ideas = []
    for line in response.content.split("\n"):
        if line.strip() and line[0].isdigit():
            ideas.append(line.split(".", 1)[1].strip())

    state.ideas = ideas
    state.selected_idea = None
    state.idea_approved = False
    return state


#HUMAN APPROVE IDEA NODE

def human_approve_idea(state: EventState):
    print("\nProposed Event Ideas:")
    for idx, idea in enumerate(state.ideas, start=1):
        print(f"{idx}. {idea}")

    print("\nOptions:")
    print("- Enter a number (1-5) to select an idea")
    print("- Enter 'r' to regenerate ideas")
    print("- Or type a custom event name")

    choice = input("\nYour choice: ").strip()

    if choice.lower() == "r":
        state.idea_approved = False
        return state

    if choice.isdigit():
        index = int(choice) - 1
        if 0 <= index < len(state.ideas):
            state.selected_idea = state.ideas[index]
            state.idea_approved = True
            return state

    if choice:
        state.selected_idea = choice
        state.idea_approved = True
        return state

    print("Invalid input. Regenerating ideas.")
    state.idea_approved = False
    return state


#FETCH DATE NODE

def fetch_dates(state: EventState):
    dates = get_available_dates()

    print("\nFetched Available Dates:")
    for d in dates:
        print("-", d)

    state.proposed_dates = dates
    state.rejected_dates.clear()
    state.selected_date = None
    state.date_approved = False

    return state


#DATE PICKING RULE BASED NODE

def pick_date_by_policy(state: EventState):
    event_name = state.selected_idea.lower()
    rejected = state.rejected_dates

    preferred_day = "Saturday"  # default fallback

    for key, day in EVENT_DAY_PREFERENCE.items():
        if event_name.startswith(key) or key in event_name:
            preferred_day = day
            break

    allowed_days = {"Friday", "Saturday"}
    valid_dates = []

    for d in state.proposed_dates:
        if d in rejected:
            continue

        weekday = datetime.strptime(d, "%Y-%m-%d").strftime("%A")
        if weekday == preferred_day and weekday in allowed_days:
            valid_dates.append(d)

    # Fallback: any Fri/Sat (still excluding rejected)
    if not valid_dates:
        for d in state.proposed_dates:
            if d in rejected:
                continue

            weekday = datetime.strptime(d, "%Y-%m-%d").strftime("%A")
            if weekday in allowed_days:
                valid_dates.append(d)

    # No valid dates → escalate
    if not valid_dates:
        state.selected_date = None
        state.date_approved = False   
        return state

    state.selected_date = valid_dates[0]
    state.date_approved = False
    return state

#HUMAN APPROVE DATE NODE

def human_approve_date(state: EventState):

    # Case 1: No policy dates left → force manual input
    if state.selected_date is None:
        print("\nNo valid dates left based on policy.")
        choice = input(
            "Please enter a custom date (YYYY-MM-DD): "
        ).strip()
    else:
        print(f"\nProposed Event Date:\n{state.selected_date}")
        choice = input(
            "Approve this date? (y/n) or enter custom date (YYYY-MM-DD): "
        ).strip()

        if choice.lower() == "y":
            state.date_approved = True
            return state

    # Case 2: Manual override (always validated)
    if "-" in choice:
        try:
            dt = datetime.strptime(choice, "%Y-%m-%d")
            weekday = dt.strftime("%A")

            # HIL for policy violation
            if weekday not in {"Friday", "Saturday"}:
                confirm = input(
                    f"⚠️ {choice} is a {weekday}, which violates policy.\n"
                    "Do you still want to proceed? (y/n): "
                ).strip().lower()

                if confirm != "y":
                    print("Okay, please choose another date.")
                    return state

            state.selected_date = choice
            state.date_approved = True
            return state

        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD.")
            return state

    # Case 3: Reject suggested policy date
    if state.selected_date is not None:
        state.rejected_dates.append(state.selected_date)

    state.date_approved = False
    return state

#SUGGEST EVENT CO-ORDINATORS 

def suggest_coordinators(state: EventState):
    candidates = fetch_candidate_coordinators(
        excluded_ids=state.rejected_coordinator_ids,
        limit=2
    )

    # Exhaustion handling
    if not candidates:
        print("\nNo new coordinators available.")
        print("Please manually enter coordinator names.")
        state.proposed_coordinators = []
        state.coordinators_approved = False
        state.coordinators_exhausted = True
        return state

    state.proposed_coordinators = [
        {
            "id": c.id,
            "name": c.name,
            "phone_number": c.phone_number,
            "events_conducted": c.events_conducted,
        }
        for c in candidates
    ]

    state.coordinators_approved = False
    state.coordinators_exhausted = False
    return state



#HUMAN APPROVAL FOR CO-ORDINATORS 


def human_approve_coordinators(state: EventState) -> EventState:
    print("\nProposed Coordinators:")

    if not state.proposed_coordinators:
        print("(none – manual input required)")
    else:
        for c in state.proposed_coordinators:
            print(
                f"- {c['name']} "
                f"(events conducted: {c['events_conducted']})"
            )

    print("\nOptions:")
    print("- Enter 'y' to approve these coordinators")
    print("- Enter 'n' to reject and regenerate")
    print("- Or enter comma-separated names to manually select coordinators")

    choice = input("\nYour choice: ").strip()

    # APPROVE AGENT PROPOSAL
    if choice.lower() == "y":
        state.final_coordinators = state.proposed_coordinators
        state.coordinators_approved = True
        return state

    # REJECT AGENT PROPOSAL
    if choice.lower() == "n":
        # remember rejected coordinator IDs
        for c in state.proposed_coordinators:
            if c["id"] not in state.rejected_coordinator_ids:
                state.rejected_coordinator_ids.append(c["id"])

        state.coordinators_approved = False
        state.coordinators_exhausted = False
        return state

    
    # MANUAL COORDINATOR OVERRIDE
    # Step 1: Try regex-based splitting (Option 2)
    names = [
        n.strip()
        for n in re.split(r",\s*|\s{2,}", choice)
        if n.strip()
    ]

    # Step 2: If regex yields only one name, try Option A reconstruction
    if len(names) <= 1:
        all_known_coordinators = fetch_candidate_coordinators(limit=1000)
        known_names = [c.name for c in all_known_coordinators]

        reconstructed = reconstruct_names_from_tokens(choice, known_names)

        if reconstructed:
            names = reconstructed
        else:
            print(
                "Ambiguous coordinator input.\n"
                "Please use comma-separated names "
                "(e.g. Arjun, David)."
            )
            state.coordinators_approved = False
            return state



    if not names:
        print("Invalid input. Regenerating coordinators.")
        state.coordinators_approved = False
        return state

    coordinators = get_coordinators_by_names(names)

    if len(coordinators) != len(names):
        print("One or more coordinator names were not found.")
        state.coordinators_approved = False
        return state

    state.final_coordinators = [
        {
            "id": c.id,
            "name": c.name,
            "phone_number": c.phone_number,
            "events_conducted": c.events_conducted,
        }
        for c in coordinators
    ]

    state.coordinators_approved = True
    state.coordinators_exhausted = False
    return state

