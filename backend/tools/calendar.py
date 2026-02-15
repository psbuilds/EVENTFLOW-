from typing import List
import csv
from pathlib import Path
from datetime import datetime, timedelta, date,time
from typing import List, Set

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

#CALENDAR INTEGRATION (Uploading events to calendars is completed)
#CONTRACT DEFINING WHAT MUST BE THE RETUNING STUFF THAT THE FUTURE CALENDARS USED MUST RETURN 
class CalendarProvider:
    """
    Contract For My Calendar Provider.
    """
    def get_available_dates(self)->List[str]:
        """
        Return Available dates in YYYY-MM-DD Format.
        """
        raise NotImplementedError
    

class GoogleCalendarProvider(CalendarProvider):

    def __init__(self,calendar_id:str,credentials_path:str):
        self.calendar_id=calendar_id
        self.creds = Credentials.from_service_account_file(
            credentials_path,
            scopes=["https://www.googleapis.com/auth/calendar"],
        )
        self.service = build("calendar", "v3", credentials=self.creds)

    def get_available_dates(self) ->List[str]:
        busy_dates=self._get_busy_dates()
        return self._compute_free_dates(busy_dates)
    
    def _get_busy_dates(self) -> Set[str]:
        tz = ZoneInfo("UTC")

        today = date.today()
        start = datetime.combine(today, time.min, tzinfo=tz)
        end = start + timedelta(days=31)

        events = self.service.events().list(
            calendarId=self.calendar_id,
            timeMin=start.isoformat(),
            timeMax=end.isoformat(),
            singleEvents=True,
            orderBy="startTime",
            timeZone="UTC",
        ).execute()

        busy = set()

        for event in events.get("items", []):
            if "date" in event["start"]:
                busy.add(event["start"]["date"])
            # Timed event
            elif "dateTime" in event["start"]:
                busy.add(event["start"]["dateTime"][:10])

        return busy
    
    def _compute_free_dates(self, busy_dates: Set[str]) -> List[str]:
        free = []
        today = date.today()

        for i in range(1, 31):
            d = today + timedelta(days=i)
            weekday = d.strftime("%A")

            if weekday not in {"Friday", "Saturday"}:
                continue

            d_str = d.isoformat()
            if d_str not in busy_dates:
                free.append(d_str)

        return free
    
    def create_event(self,title: str,description: str,event_date: str,):
        event = {
        "summary": title,
        "description": description + "\n\nCreated by CSI Event Agent",
        "start": {
            "date": event_date,
        },
        "end": {
            "date": event_date,
        },
        }

        created_event = self.service.events().insert(
            calendarId=self.calendar_id,
            body=event,
        ).execute()

        return created_event["id"]
    


    

class CSVCalendarProvider(CalendarProvider):
    """
    Reads available dates from a CSV file.
    """

    def __init__(self, csv_path: str):
        self.csv_path = Path(csv_path)

    def get_available_dates(self) -> List[str]:
        dates = []

        if not self.csv_path.exists():
            return dates

        with open(self.csv_path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                dates.append(row["date"])

        return dates



class MockCalendarProvider(CalendarProvider):
    """
    Mock Provider for local tests.
    """
    def get_available_dates(self):
        return [
        "2025-01-10",  # Friday
        "2025-01-11",  # Saturday 
        "2025-01-17",  # Friday
        ]
    
# Default provider (Phase 1 uses mock)
_PROVIDER: CalendarProvider = MockCalendarProvider()
def get_available_dates() ->List[str]:
    """
    Public API used by graph nodes.
    """
    return _PROVIDER.get_available_dates()


#HELPER FUNCTION TO SET REQUIRED CALENDAR PROVIDER
def set_calendar_provider(provider:CalendarProvider):
    global _PROVIDER
    _PROVIDER=provider

def create_calendar_event(
    title: str,
    description: str,
    event_date: str,
):
    if not isinstance(_PROVIDER, GoogleCalendarProvider):
        raise RuntimeError(
            "Current calendar provider does not support writing events"
        )

    return _PROVIDER.create_event(
        title=title,
        description=description,
        event_date=event_date,
    )
