from sqlalchemy import Column, Integer, String, Boolean, Date
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Coordinator(Base):
    __tablename__ = "coordinators"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    phone_number = Column(String, nullable=False)  # WhatsApp-ready (E.164)
    events_conducted = Column(Integer, default=0)
    last_event_date = Column(Date, nullable=True)
    is_active = Column(Boolean, default=True)
