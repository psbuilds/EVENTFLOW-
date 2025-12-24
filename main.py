from graph.graph import build_graph

if __name__ == "__main__":
    app = build_graph()

    initial_state = {
        "idea": None,
        "idea_approved": False,
        "proposed_dates": [],
        "selected_date": None,
        "coordinators": [],
        "writeup": None,
    }

    final_state = app.invoke(initial_state)

    print("\nFinal State:")
    print(final_state)
