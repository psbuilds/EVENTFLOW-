from graph.state import EventState
from graph.graph import build_graph
from tools.calendar import set_calendar_provider,GoogleCalendarProvider
if __name__ == "__main__":
    # main.py
    # main.py
    set_calendar_provider(
        GoogleCalendarProvider(
        calendar_id="csi-calendar-bot@csi-event-agent.iam.gserviceaccount.com",
        credentials_path="config/google_calendar_sa.json",
        )
    )

    app = build_graph()

    initial_state = EventState()  

    final_state = app.invoke(initial_state)

    print("\nFinal State:")
    print(final_state)
