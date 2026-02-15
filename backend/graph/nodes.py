from datetime import datetime

from backend.graph.state import EventState
from backend.tools.calendar import get_available_dates
from backend.config.llm import get_llm
from backend.config.settings import EVENT_DAY_PREFERENCE
from backend.tools.coordinators import fetch_candidate_coordinators,reconstruct_names_from_tokens,increment_events_conducted
from backend.tools.calendar import create_calendar_event
from backend.tools.calendar import create_calendar_event

from backend.db.repository import get_coordinators_by_names


import re  # for smarter parsing

import json #for json returning in write-up node

#SUGGEST IDEA NODE

def suggest_event_idea(state: EventState):
    llm = get_llm()
    prompt = (
    "You are organizing a CSI college technical event.\n\n"
    "Previously suggested ideas (DO NOT repeat, rephrase, or create close variants of these):\n"
    f"{state.previous_ideas}\n\n"
    "Generate exactly 5 NEW and DISTINCT event ideas.\n"
    "Return them as a numbered list (1 to 5).\n"
    "Generate a one-line description for each idea.\n"
)

    response = llm.invoke(prompt,temperature=0.7)

    ideas = []
    for line in response.content.split("\n"):
        if line.strip() and line[0].isdigit():
            ideas.append(line.split(".", 1)[1].strip())

    state.ideas = ideas
    state.previous_ideas.extend(ideas)
    state.selected_idea = None
    state.idea_approved = False
    return state


#HUMAN APPROVE IDEA NODE

def human_approve_idea(state: EventState):
    '''print("\nProposed Event Ideas:")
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
    return state'''
    # Asking for input phase
    if state.user_response is None:
        state.awaiting_input = True
        state.prompt={
            "type":"approve_idea",
            "ideas":state.ideas,
            "instructions": (
                "Select a number (1-5), "
                "'r' to regenerate ideas, "
                "or type a custom event name."
            ),
        }
        return state
    
    # Once user input is given processing the input
    choice = state.user_response.strip()
    state.user_response = None
    if choice.lower() == 'r':
        state.idea_approved = False
    
    elif choice.isdigit():
        index = int(choice) - 1
        if 0 <= index < len(state.ideas):
            state.selected_idea = state.ideas[index]
            state.idea_approved = True
        else:
            state.idea_approved = False
    
    elif choice:
        state.selected_idea = choice
        state.idea_approved = True
    
    else:
        state.idea_approved = False
    
    state.awaiting_input = False
    state.prompt = None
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

    preferred_day = "Friday"  # default fallback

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
            
            #Additional Check to see if manual date is in propsed dates if not reject it 
            if choice not in state.proposed_dates:
                confirm=input(
                    f"{choice} is NOT available on the calendar (already busy).\n"
                "Do you still want to proceed? (y/n): "
                ).strip().lower()

                if confirm!='y':
                    print("Okay, Please Choose Another Date.")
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


#EVENT WRITE-UP NODE INITIAL GENERATION

def generate_event_writeup(state: EventState):
    llm = get_llm()

    coordinator_names = ", ".join(
        c["name"] for c in state.final_coordinators
    )
    #Prompt Must be changed later as the one being used is weak and has much more scope for improvements.
    prompt = f"""
    You are a JSON generator.

    Return a JSON object with EXACTLY this schema:
    {{
    "title": "string",
    "tagline": "string",
    "description": "single paragraph string, no newline characters",
    "objectives": ["string", "string", "string"],
    "event_format": "string",
    "target_audience": "string",
    "expected_outcomes": ["string", "string"]
    }}

    Rules:
    - Output must start with '{{' and end with '}}'
    - No markdown
    - No explanations
    - No newline characters inside string values
    - Arrays must be valid JSON arrays

    Event Name: {state.selected_idea}
    Event Date: {state.selected_date}
    Coordinators: {coordinator_names}
    """


    response = llm.invoke(prompt)

    try:
        state.writeup = json.loads(response.content)
        state.writeup_approved = False
    except Exception:
        print("Failed to parse write-up. Regenerating.")
        state.writeup = None
        state.writeup_approved = False

    return state


#HUMAN APPROVAL NODE FOR EVENT WRITEUP

def human_review_writeup(state: EventState):
    #Fail safe in case writeup is not generated
    if state.writeup is None:
        print("NO Valid Write-Up For Review")
        return state 
    print("\n EVENT WRITE-UP \n")

    for key, value in state.writeup.items():
        print(f"{key.upper()}:")
        if isinstance(value, list):
            for item in value:
                print(f"- {item}")
        else:
            print(value)
        print()

    print("Options:")
    print("1. Approve write-up")
    print("2. Regenerate entire write-up")
    print("3. Edit a specific section")

    choice = input("\nYour choice: ").strip()

    # APPROVE
    if choice == "1":
        state.writeup_approved = True
        return state

    # FULL REGENERATE
    if choice == "2":
        state.writeup = None
        state.writeup_approved = False
        return state

    # SECTION EDIT
    if choice == "3":
        print("\nWhich section do you want to edit?")
        sections = list(state.writeup.keys())
        for i, section in enumerate(sections, start=1):
            print(f"{i}. {section}")

        idx = input("\nEnter section number: ").strip()

        if not idx.isdigit():
            print("Invalid choice.")
            return state

        section_name = sections[int(idx) - 1]
        feedback = input(
            f"\nEnter feedback for '{section_name}': "
        ).strip()

        llm = get_llm()
        event_year = state.selected_date.split("-")[0]
        coordinator_names = ", ".join(
            c["name"] for c in state.final_coordinators
        )

        strict_sections = {"title", "tagline"}

        if section_name in strict_sections:
            prompt = f"""
        Replace the {section_name} EXACTLY with the user's input.
        Do not add, remove, embellish, or rephrase anything.

        IMPORTANT:
        - Use the correct event year: {event_year}
        - Do NOT add extra words

        User Input:
        {feedback}

        Return ONLY the updated {section_name}.
        """
        else:
            prompt = f"""
        You are editing a single section of an official CSI event write-up.

        Fixed Context (DO NOT CHANGE):
        - Event Name: {state.selected_idea}
        - Event Year: {event_year}
        - Event Date: {state.selected_date}
        - Coordinators: {coordinator_names}

        Section to Edit: {section_name}

        Current Content:
        {state.writeup[section_name]}

        User Feedback:
        {feedback}

        Rules:
        - Update ONLY this section
        - Keep formatting consistent
        - Do NOT change event year, date, or coordinators
        - If editing event_format, return a SINGLE descriptive paragraph (no JSON)

        Return ONLY the updated content for this section.
        """



        response = llm.invoke(prompt)

        # Replace only that section
        if section_name in ["objectives", "expected_outcomes"]:
            state.writeup[section_name] = [
                line.strip("- ").strip()
                for line in response.content.split("\n")
                if line.strip()
            ]
        else:
            state.writeup[section_name] = response.content.strip()

        state.writeup_approved = False
        return state

    print("Invalid input.")
    return state


#PUBLISH EVENT TO CALENDAR
def publish_event_to_calendar(state: EventState):
    # Safety (only publish once)
    if getattr(state, "calendar_event_id", None):
        return state

    event_id = create_calendar_event(
        title=state.writeup["title"],
        description=state.writeup["description"],
        event_date=state.selected_date,
    )

    state.calendar_event_id = event_id
    print(f"Event created on Google Calendar (ID: {event_id})")

    return state

#To be added as final node after entire workflow to update number of events column
def persist_coordinator_updates(state:EventState)->EventState:
    if not state.writeup_approved:
        return state
    if state.coordinator_updates_persisted:
        return state                                #Prevent mulitple updates in a single session
    
    increment_events_conducted(state.final_coordinators)
    state.coordinator_updates_persisted=True
    return state

