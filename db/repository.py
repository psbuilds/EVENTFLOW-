from sqlalchemy import create_engine, asc
from sqlalchemy.orm import sessionmaker
from db.models import Coordinator

DATABASE_URL = "sqlite:///coordinators.db"

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

def get_least_used_coordinators(limit=2):
    session = Session()

    coordinators = (
        session.query(Coordinator)
        .filter(Coordinator.is_active == True)
        .order_by(
            asc(Coordinator.events_conducted),
            asc(Coordinator.last_event_date)
        )
        .limit(limit)
        .all()
    )

    session.close()
    return coordinators

from sqlalchemy import asc
from db.models import Coordinator

def get_least_used_coordinators_excluding(
    excluded_ids: list[int],
    limit: int = 2
):
    session = Session()

    query = session.query(Coordinator).filter(Coordinator.is_active == True)

    # Exclude previously rejected coordinators
    if excluded_ids:
        query = query.filter(~Coordinator.id.in_(excluded_ids))

    coordinators = (
        query
        .order_by(
            asc(Coordinator.events_conducted),
            asc(Coordinator.last_event_date)
        )
        .limit(limit)
        .all()
    )

    session.close()
    return coordinators

def get_coordinators_by_names(names: list[str]):
    session = Session()

    coordinators = (
        session.query(Coordinator)
        .filter(Coordinator.is_active == True)
        .filter(Coordinator.name.in_(names))
        .all()
    )

    session.close()
    return coordinators


