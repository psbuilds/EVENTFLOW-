from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.db.models import Base, Coordinator

DATABASE_URL = "sqlite:///coordinators.db"

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(engine)

    session = Session()

    # Seed data only if empty
    if session.query(Coordinator).count() == 0:
        session.add_all([
            Coordinator(
                name="Suraj Panickar",
                phone_number="+919812345678",
                events_conducted=0
            ),
            Coordinator(
                name="Abhishek",
                phone_number="+919998887776",
                events_conducted=1
            ),
            Coordinator(
                name="Gayathri",
                phone_number="+919876543210",
                events_conducted=1
            ),
        ])
        session.commit()

    session.close()

if __name__ == "__main__":
    init_db()
    print("Coordinator DB initialized")
