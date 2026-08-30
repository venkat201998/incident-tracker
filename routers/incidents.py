from fastapi import HTTPException, Depends, APIRouter
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from enum import Enum
from database import get_db
from models import IncidentDB
from sqlalchemy.orm import Session

router = APIRouter(
    prefix='/api/v1/incidents',
    tags=['Incidents']
)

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

@router.post('/', response_model=Incident)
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

@router.put('/{id}', response_model=Incident)
def update_incident(incident: Incident, id: int, db: Session = Depends(get_db)):
    db_incident = db.query(IncidentDB).filter(IncidentDB.id == id).first()
    if db_incident is None:
        raise HTTPException(status_code=404, detail=f"Incident with id: {id} not found")

    db_incident.external_incident_id = incident.external_incident_id
    db_incident.service = incident.service
    db_incident.title = incident.title
    db_incident.severity = incident.severity.value
    db_incident.status = incident.status.value

    db.commit()
    db.refresh(db_incident)

    return db_incident

@router.get('/', response_model=list[Incident])
def get_incidents(db: Session = Depends(get_db)):
    return db.query(IncidentDB).all()

@router.get('/{id}', response_model=Incident)
def get_incident(id: int, db: Session = Depends(get_db)):
    incident = db.query(IncidentDB).filter(IncidentDB.id == id).first()
    if incident is None:
        raise HTTPException(status_code=404, detail=f"Incident with id: {id} not found")
    return incident
