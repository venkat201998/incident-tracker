from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from database import get_db
from sqlalchemy.orm import Session
from models import IncidentDB

from routers.incidents import Incident, Severity, IncidentStatus

import os
import hmac
import hashlib

router = APIRouter(
    prefix='/api/v1/webhooks',
    tags=["PagerDuty"]
)

class PagerDutyService(BaseModel):
    summary: str

class PagerDutyIncident(BaseModel):
    id: str
    summary: str
    status: str
    urgency: str | None = None
    service: PagerDutyService

class PagerDutyEvent(BaseModel):
    event_type: str
    data: PagerDutyIncident

def map_pagerduty_to_incident(payload: PagerDutyEvent) -> Incident:
    severity_map = {
        "high": Severity.P1,
        "low": Severity.P3
    }

    status_map = {
        "triggered": IncidentStatus.OPEN,
        "acknowledged": IncidentStatus.ACKNOWLEDGED,
        "resolved": IncidentStatus.RESOLVED
    }

    status = status_map.get(payload.data.status)

    if status is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported PagerDuty event type: {payload.data.status}"
        )

    return Incident(
        external_incident_id = payload.data.id,
        service = payload.data.service.summary,
        title = payload.data.summary,
        severity = severity_map.get(payload.data.urgency, Severity.P3),
        status = status
    )

def verify_signature(body: bytes, signature: str | None):
    secret = os.getenv("PAGERDUTY_WEBHOOK_SECRET")

    if not secret or not signature:
        raise HTTPException(
            status_code=403,
            detail=f"Missing webhook signature"
        )

    expected = hmac.new(
        secret.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    recieved = signature.removeprefix("v1=")

    if not hmac.compare_digest(expected, recieved):
        raise HTTPException(
            status_code=403,
            detail=f"Invalid webhook signature"
        )

@router.post('/pagerduty')
async def pagerduty_webhook(request: Request, db: Session = Depends(get_db)):
    body = await request.body()
    signature = request.headers.get(
        "x-pagerduty-signature"
    )

    verify_signature(body, signature)

    payload = PagerDutyEvent.model_validate_json(body)
    incident = map_pagerduty_to_incident(payload)

    db_incident = db.query(IncidentDB).filter(IncidentDB.external_incident_id == incident.external_incident_id).first()
    if db_incident:
        db_incident.service = incident.service
        db_incident.title = incident.title
        db_incident.severity = incident.severity.value
        db_incident.status = incident.status.value
    else:
        db_incident = IncidentDB(
            external_incident_id = incident.external_incident_id,
            service = incident.service,
            title = incident.title,
            severity = incident.severity.value,
            status = incident.status.value
        )
        db.add(db_incident)

    db.commit()
    return db.refresh(db_incident)
