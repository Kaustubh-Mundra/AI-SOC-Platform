# Detection Rules Specification

This document describes the structure of detection rules and how to implement new rules within the platform.

---

## Current Rules

### Authentication Brute-Force

- **Target Event Type**: `failed_login`
- **Severity Condition**: `high` or `critical`
- **Rule Action**: Instantiates a `Possible Brute-Force Attack` alert, opens a corresponding `Incident`, and queues an AI analysis task.

---

## Authoring New Rules

Detection rules are evaluated in `analyze_event()` inside `backend/services/detection.py`.

### Example: Reconnaissance / Port Scan Rule

```python
if event.event_type == "port_scan" and event.severity.lower() in {"high", "critical"}:
    alert = Alert(
        event_id=event.id,
        title="Host Reconnaissance / Port Scan",
        description=f"Port scan pattern observed from {event.source_ip or 'unknown IP'}.",
        severity=event.severity,
        status="open",
    )
```

### Example: Web Exploitation Pattern

```python
sqli_keywords = {"union select", "1=1", "information_schema", "sleep("}
if any(kw in event.message.lower() for kw in sqli_keywords):
    alert = Alert(
        event_id=event.id,
        title="SQL Injection Exploit Pattern Detected",
        description=f"SQL injection syntax matched in request payload from {event.source_ip}.",
        severity="critical",
        status="open",
    )
```

---

## AI Analysis Schema

When an alert triggers, `backend/services/ai_analysis.py` prompts the local Ollama LLM with strict JSON output constraints:

```json
{
  "classification": "Threat category classification (e.g. Credential Access)",
  "confidence": 0.95,
  "explanation": "Concise technical explanation of observed activity",
  "recommended_action": "Actionable steps for the SOC analyst to mitigate the threat"
}
```

The response is validated against the Pydantic `AIAnalysisResponse` model before persisting to the database.
