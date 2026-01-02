from typing import List
import csv
from pathlib import Path


#CALENDAR INTEGRATION PHASE 1(READ ONLY)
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