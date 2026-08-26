import json
import logging
import os

from pydantic import ValidationError
import requests
from sqlalchemy.orm import Session

from backend.models import AIAnalysis, Alert
from backend.schemas import AIAnalysisResponse

logger = logging.getLogger(__name__)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")


def analyze_alert(alert: Alert, db: Session) -> AIAnalysis:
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

    analysis_data = None

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
            },
            timeout=30,
        )
        response.raise_for_status()

        result = response.json()
        ai_response = result.get("response", "").strip()

        parsed_response = json.loads(ai_response)
        validated_analysis = AIAnalysisResponse.model_validate(parsed_response)
        analysis_data = {
            "classification": validated_analysis.classification,
            "confidence": validated_analysis.confidence,
            "explanation": validated_analysis.explanation,
            "recommended_action": validated_analysis.recommended_action,
        }
    except (requests.RequestException, json.JSONDecodeError, ValidationError) as exc:
        logger.warning(
            f"AI analysis failed for alert {alert.id} ({OLLAMA_MODEL} at {OLLAMA_URL}): {exc}"
        )
        analysis_data = {
            "classification": "Unclassified (AI Unavailable)",
            "confidence": 0.0,
            "explanation": f"Automated AI analysis unavailable: {type(exc).__name__}",
            "recommended_action": "Conduct manual triage and verify Ollama service availability.",
        }
    except Exception as exc:
        logger.error(f"Unexpected error during AI analysis for alert {alert.id}: {exc}")
        analysis_data = {
            "classification": "Unclassified (Error)",
            "confidence": 0.0,
            "explanation": "An unexpected error occurred during AI analysis.",
            "recommended_action": "Manual review required.",
        }

    analysis = AIAnalysis(
        alert_id=alert.id,
        classification=analysis_data["classification"],
        confidence=analysis_data["confidence"],
        explanation=analysis_data["explanation"],
        recommended_action=analysis_data["recommended_action"],
    )

    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    return analysis