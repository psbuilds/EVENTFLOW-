from graph.state import EventState
from graph.graph import build_graph

if __name__ == "__main__":
    app = build_graph()

    initial_state = EventState()  

    final_state = app.invoke(initial_state)

    print("\nFinal State:")
    print(final_state)
