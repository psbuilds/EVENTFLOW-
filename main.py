# main.py

import sys
import asyncio

from backend.tools.calendar import set_calendar_provider, GoogleCalendarProvider


def setup_calendar():
    set_calendar_provider(
        GoogleCalendarProvider(
            calendar_id="sbrsetcsi@gmail.com",
            credentials_path="backend/config/google_calendar_sa.json",
        )
    )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python main.py cli")
        print("  python main.py discord")
        exit()

    setup_calendar()

    mode = sys.argv[1]

    if mode == "cli":
        from interfaces.cli_app import run_cli
        asyncio.run(run_cli())

    elif mode == "discord":
        from interfaces.discord_bot import run_discord
        run_discord()

    else:
        print("Invalid mode.")
