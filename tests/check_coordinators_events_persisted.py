from backend.db.init_db import Session
from backend.db.models import Coordinator

db = Session()

print("\nCoordinator table snapshot:\n")

coords = db.query(Coordinator).all()
for c in coords:
    print(
        f"ID={c.id}, "
        f"Name={c.name}, "
        f"Events Conducted={c.events_conducted}"
    )

db.close()
