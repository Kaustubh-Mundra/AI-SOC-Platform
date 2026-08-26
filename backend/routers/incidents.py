from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query

from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.auth.dependencies import require_analyst, require_viewer
from backend.database import get_db
from backend.models import Incident


router = APIRouter(
    prefix="/api/v1/incidents",
    tags=["Incidents"]
)


class IncidentStatusUpdate(BaseModel):
    status: str


@router.get("/", dependencies=[Depends(require_viewer)])
def get_incidents(
    limit: int = Query(default=50, ge=1, le=500, description="Max number of incidents to return"),
    offset: int = Query(default=0, ge=0, description="Number of incidents to skip"),
    severity: str | None = Query(default=None, description="Filter by severity"),
    status: str | None = Query(default=None, description="Filter by status"),
    db: Session = Depends(get_db),
):
    query = db.query(Incident)

    if severity:
        query = query.filter(Incident.severity == severity.lower())
    if status:
        query = query.filter(Incident.status == status.lower())

    return query.order_by(Incident.created_at.desc(), Incident.id.desc()).offset(offset).limit(limit).all()


@router.get("/{incident_id}", dependencies=[Depends(require_viewer)])
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return incident


@router.patch("/{incident_id}/status", dependencies=[Depends(require_analyst)])
def update_incident_status(
    incident_id: int,
    update: IncidentStatusUpdate,
    db: Session = Depends(get_db)
):
    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    allowed_statuses = {
        "open",
        "investigating",
        "resolved",
    }

    if update.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Status must be one of: {allowed_statuses}"
        )

    incident.status = update.status

    if update.status == "resolved":
        incident.resolved_at = datetime.now(timezone.utc)


    db.commit()
    db.refresh(incident)

    return incident