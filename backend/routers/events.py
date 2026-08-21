from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.services.detection import analyze_event
from backend.database import get_db
from backend.models import Event
from backend.schemas import EventCreate, EventResponse


router = APIRouter(
    prefix="/api/v1/events",
    tags=["Events"]
)


@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED
)
def create_event(
    event: EventCreate,
    db: Session = Depends(get_db)
):
    db_event = Event(
        source=event.source,
        event_type=event.event_type,
        severity=event.severity,
        message=event.message,
        source_ip=event.source_ip,
        destination_ip=event.destination_ip,
    )

    db.add(db_event)
    db.commit()
    db.refresh(db_event)

    analyze_event(db_event, db)

    return db_event