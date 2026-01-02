from graph.state import EventState
from graph.graph import build_graph
from tools.calendar import set_calendar_provider,CSVCalendarProvider

if __name__ == "__main__":
    set_calendar_provider(CSVCalendarProvider("data/calendar.csv"))
    app = build_graph()

    initial_state = EventState()  

    final_state = app.invoke(initial_state)

    print("\nFinal State:")
    print(final_state)
