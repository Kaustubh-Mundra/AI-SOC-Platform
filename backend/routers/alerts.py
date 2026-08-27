from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.auth.dependencies import require_viewer
from backend.database import get_db
from backend.models import Alert


router = APIRouter(
    prefix="/api/v1/alerts",
    tags=["Alerts"]
)


@router.get("/", dependencies=[Depends(require_viewer)])
def get_alerts(
    limit: int = Query(default=50, ge=1, le=500, description="Max number of alerts to return"),
    offset: int = Query(default=0, ge=0, description="Number of alerts to skip"),
    severity: str | None = Query(default=None, description="Filter by severity"),
    status: str | None = Query(default=None, description="Filter by status"),
    db: Session = Depends(get_db),
):
    query = db.query(Alert)

    if severity:
        query = query.filter(Alert.severity == severity.lower())
    if status:
        query = query.filter(Alert.status == status.lower())

    return query.order_by(Alert.created_at.desc(), Alert.id.desc()).offset(offset).limit(limit).all()


@router.get("/{alert_id}", dependencies=[Depends(require_viewer)])
def get_alert(
    alert_id: int,
    db: Session = Depends(get_db)
):
    alert = (
        db.query(Alert)
        .filter(Alert.id == alert_id)
        .first()
    )

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    return alert