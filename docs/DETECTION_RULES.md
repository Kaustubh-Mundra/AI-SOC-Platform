# 🔍 Detection Rules & Threat Correlation Guide

This document describes how detection rules operate in the **AI SOC Platform** and how to author new detection criteria.

---

## 🎯 Current Built-in Rules

### 1. Brute-Force Authentication Detection
* **Trigger Condition:**
  * `event_type == "failed_login"`
  * `severity in ("high", "critical")`
* **Triggered Alert:** `Possible Brute-Force Attack`
* **Escalation:** Automatic generation of an open **Incident** and dispatch to local **Ollama** for classification and remediation recommendations.

---

## 🛠️ Adding New Detection Rules

To add a new rule, extend `analyze_event()` in [`backend/services/detection.py`](file:///g:/Projects/AI-SOC-Platform/backend/services/detection.py):

```python
# Example: Port Scan / Reconnaissance Detection
if event.event_type == "port_scan" and event.severity.lower() in {"high", "critical"}:
    alert = Alert(
        event_id=event.id,
        title="Host Reconnaissance / Port Scan",
        description=f"Port scan activity observed from source IP {event.source_ip}.",
        severity=event.severity,
        status="open",
    )

# Example: SQL Injection Attempt Detection
if "union select" in event.message.lower() or "1=1" in event.message.lower():
    alert = Alert(
        event_id=event.id,
        title="SQL Injection Exploit Pattern Detected",
        description=f"SQLi payload string identified in web request log from {event.source_ip}.",
        severity="critical",
        status="open",
    )
```

---

## 🧠 AI Prompt Structure for Analysis

When an alert is generated, `backend/services/ai_analysis.py` queries the local Ollama LLM (`qwen3:4b`) using this system prompt:

```text
You are a cybersecurity analyst working in a Security Operations Center.

Analyze this security alert:
Alert title: {alert.title}
Description: {alert.description}
Severity: {alert.severity}

Return ONLY valid JSON with:
- "classification": threat category
- "confidence": number between 0.0 and 1.0
- "explanation": concise explanation
- "recommended_action": recommended SOC analyst action
```
