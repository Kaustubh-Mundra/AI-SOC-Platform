import json

import requests
from sqlalchemy.orm import Session

from backend.models import AIAnalysis, Alert
from backend.schemas import AIAnalysisResponse


OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen3:4b"


def analyze_alert(alert: Alert, db: Session):
    prompt = f"""
You are a cybersecurity analyst working in a Security Operations Center.

Analyze this security alert:

Alert title: {alert.title}
Description: {alert.description}
Severity: {alert.severity}

Return ONLY valid JSON.

The JSON must contain exactly these fields:

{{
    "classification": "threat category",
    "confidence": 0.0,
    "explanation": "short explanation",
    "recommended_action": "recommended SOC analyst action"
}}

Rules:
- confidence must be a number between 0.0 and 1.0
- Do not use Markdown
- Do not use code fences
- Do not include any text before or after the JSON
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "format": "json",
        },
        timeout=120,
    )

    response.raise_for_status()

    result = response.json()

    ai_response = result.get("response", "").strip()

    parsed_response = json.loads(ai_response)

    validated_analysis = AIAnalysisResponse.model_validate(
        parsed_response
    )

    analysis = AIAnalysis(
        alert_id=alert.id,
        classification=validated_analysis.classification,
        confidence=validated_analysis.confidence,
        explanation=validated_analysis.explanation,
        recommended_action=validated_analysis.recommended_action,
    )

    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    return analysis