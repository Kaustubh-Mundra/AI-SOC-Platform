from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.services.detection import analyze_event
from backend.auth.dependencies import require_analyst, require_viewer
from backend.database import get_db
from backend.models import Event
from backend.schemas import EventCreate, EventResponse


router = APIRouter(
    prefix="/api/v1/events",
    tags=["Events"]
)


@router.get("/", dependencies=[Depends(require_viewer)])
def get_events(db: Session = Depends(get_db)):
    return db.query(Event).all()


@router.get("/{event_id}", dependencies=[Depends(require_viewer)])
def get_event(
    event_id: int,
    db: Session = Depends(get_db)
):
    event = (
        db.query(Event)
        .filter(Event.id == event_id)
        .first()
    )

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return event


@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_analyst)]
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