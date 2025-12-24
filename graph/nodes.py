from graph.state import EventState
from tools.calendar import get_available_dates
from config.llm import get_llm

#SUGGEST IDEA NODE
def suggest_event_idea(state: EventState) -> EventState:
    llm=get_llm()
    prompt=(
        "You are organizing a CSI college technical event.\n"
        "Generate exactly 5 distinct event ideas.\n"
        "Return them as a numbered list (1 to 5).\n"
        "Generate a one line description for the each idea."
    )
    response=llm.invoke(prompt)

    ideas=[]
    for line in response.content.split("\n"):
        if line.strip() and line[0].isdigit():
            ideas.append(line.split(".", 1)[1].strip())

    state["ideas"] = ideas
    state["selected_idea"] = None
    state["idea_approved"] = False

    return state


#APPROVE IDEA NODE(HUMAN)
def human_approve_idea(state: EventState) -> EventState:
    print("\nProposed Event Idea:")
    for idx, idea in enumerate(state["ideas"], start=1):
        print(f"{idx}. {idea}")

    choice = input(
        "\nSelect an idea number (1-5) or enter 'r' to regenerate: "
    ).strip().lower()

    if choice=='r':
        state["idea_approved"]=False
        return state

    if choice.isdigit():
        index = int(choice) - 1
        if 0 <= index < len(state["ideas"]):
            state["selected_idea"] = state["ideas"][index]
            state["idea_approved"] = True
            return state
    
    print("Invalid input. Regenerating ideas.")
    state["idea_approved"] = False
    return state
    
    


#FETCH DATE NODE
def fetch_dates(state: EventState) -> EventState:
    state["proposed_dates"] = get_available_dates()
    print("\nFetched Available Dates:")
    for d in state["proposed_dates"]:
        print("-", d)
    return state