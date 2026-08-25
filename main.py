from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from enum import Enum
from database import Base, engine, get_db
from models import IncidentDB
from sqlalchemy.orm import Session

app = FastAPI()
Base.metadata.create_all(bind=engine)

class Severity(str, Enum):
    P0 = "P0",
    P1 = "P1",
    P2 = "P2",
    P3 = "P3",
    P4 = "P4"

class IncidentStatus(str, Enum):
    OPEN = "Open",
    ACKNOWLEDGED = "Acknowledged"
    RESOLVED = "Resolved"

class Incident(BaseModel):
    id: int | None = None
    external_incident_id: str
    service: str
    title: str
    severity: Severity
    status: IncidentStatus
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

incidents = []

@app.post('/incidents', response_model=Incident)
def post_incidents(incident: Incident, db: Session = Depends(get_db)):
    db_incident = IncidentDB(
        external_incident_id = incident.external_incident_id,
        service = incident.service,
        severity = incident.severity,
        title = incident.title,
        status = incident.status

    )
    db.add(db_incident)
    db.commit()
    db.refresh(db_incident)

    return db_incident

@app.get('/incidents', response_model=list[Incident])
def get_incidents(db: Session = Depends(get_db)):
    return db.query(IncidentDB).all()

@app.get('/incidents/{id}', response_model=Incident)
def get_incident(id: int, db: Session = Depends(get_db)):
    incident = db.query(IncidentDB).filter(IncidentDB.id == id).first()
    if incident is None:
        raise HTTPException(status_code=404, detail=f"Incident with id: {id} not found")
    return incident

def __init__():
    print('Hello World!!')

__init__()