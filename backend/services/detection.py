import logging
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend.models import Alert, Event, Incident
from backend.services.ai_analysis import analyze_alert

logger = logging.getLogger(__name__)


def analyze_event(event: Event, db: Session) -> Alert | None:
    alert = None

    if event.event_type == "failed_login" and event.severity.lower() in {
        "high",
        "critical",
    }:
        alert = Alert(
            event_id=event.id,
            title="Possible Brute-Force Attack",
            description=(
                f"Multiple or suspicious authentication failures detected from "
                f"{event.source_ip or 'unknown source'}."
            ),
            severity=event.severity,
            status="open",
        )

    if alert:
        db.add(alert)
        db.commit()
        db.refresh(alert)
        logger.info(f"Alert #{alert.id} generated for Event #{event.id}")

        # Run AI analysis (handles Ollama failures gracefully)
        try:
            analyze_alert(alert, db)
        except Exception as exc:
            logger.error(f"Failed to analyze alert #{alert.id}: {exc}")

        # Create incident
        incident = Incident(
            alert_id=alert.id,
            title=alert.title,
            description=alert.description,
            severity=alert.severity,
            status="open",
        )

        db.add(incident)
        db.commit()
        db.refresh(incident)
        logger.info(f"Incident #{incident.id} created for Alert #{alert.id}")

    return alert


def process_event_pipeline(event_id: int) -> None:
    """
    Background worker task to process detection and AI enrichment
    in an isolated database session.
    """
    with SessionLocal() as db:
        try:
            event = db.query(Event).filter(Event.id == event_id).first()
            if not event:
                logger.warning(f"Event #{event_id} not found for background pipeline.")
                return

            analyze_event(event, db)
        except Exception as exc:
            logger.error(f"Error in background event processing pipeline for event #{event_id}: {exc}")