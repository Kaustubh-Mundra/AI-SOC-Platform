from sqlalchemy.orm import Session

from backend.models import Alert, Event, Incident
from backend.services.ai_analysis import analyze_alert


def analyze_event(event: Event, db: Session):
    alert = None

    if event.event_type == "failed_login" and event.severity.lower() in {
        "high",
        "critical",
    }:
        alert = Alert(
            event_id=event.id,
            title="Possible Brute-Force Attack",
            description=(
                "Multiple or suspicious authentication failures "
                "were detected."
            ),
            severity=event.severity,
            status="open",
        )

    if alert:
        db.add(alert)
        db.commit()
        db.refresh(alert)

        # Run AI analysis
        analyze_alert(alert, db)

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

    return alert