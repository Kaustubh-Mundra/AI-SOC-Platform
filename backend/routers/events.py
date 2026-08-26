from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.services.detection import process_event_pipeline
from backend.auth.dependencies import require_analyst, require_viewer
from backend.database import get_db
from backend.models import Event
from backend.schemas import EventCreate, EventResponse


router = APIRouter(
    prefix="/api/v1/events",
    tags=["Events"]
)


@router.get("/", dependencies=[Depends(require_viewer)])
def get_events(
    limit: int = Query(default=50, ge=1, le=500, description="Max number of events to return"),
    offset: int = Query(default=0, ge=0, description="Number of events to skip"),
    severity: str | None = Query(default=None, description="Filter by severity"),
    event_type: str | None = Query(default=None, description="Filter by event type"),
    source_ip: str | None = Query(default=None, description="Filter by source IP"),
    search: str | None = Query(default=None, description="Search across message, source, or event type"),
    db: Session = Depends(get_db),
):
    query = db.query(Event)

    if severity:
        query = query.filter(Event.severity == severity.lower())
    if event_type:
        query = query.filter(Event.event_type == event_type)
    if source_ip:
        query = query.filter(Event.source_ip == source_ip)
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                Event.message.ilike(search_pattern),
                Event.source.ilike(search_pattern),
                Event.event_type.ilike(search_pattern),
                Event.source_ip.ilike(search_pattern),
            )
        )

    return query.order_by(Event.timestamp.desc(), Event.id.desc()).offset(offset).limit(limit).all()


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
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    db_event = Event(
        source=event.source,
        event_type=event.event_type,
        severity=event.severity.lower(),
        message=event.message,
        source_ip=event.source_ip,
        destination_ip=event.destination_ip,
    )

    db.add(db_event)
    db.commit()
    db.refresh(db_event)

    # Trigger detection & AI analysis asynchronously in the background
    background_tasks.add_task(process_event_pipeline, db_event.id)

    return db_event