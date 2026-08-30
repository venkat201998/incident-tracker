from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime
from database import Base

class IncidentDB(Base):
    __tablename__ = "incidents"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    external_incident_id = Column(
        String,
        nullable=False,
        unique=True
    )

    service = Column(
        String,
        nullable=False
    )

    title = Column(
        String,
        nullable=False
    )

    severity = Column(
        String,
        nullable=False
    )

    status = Column(
        String,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )