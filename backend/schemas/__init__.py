from backend.schemas.user import (
    UserBase,
    UserCreate,
    UserLogin,
    UserResponse,
    Token,
    TokenData,
)

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    source: str
    event_type: str
    severity: str
    message: str
    source_ip: str | None = None
    destination_ip: str | None = None


class EventResponse(EventCreate):
    id: int
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


class AIAnalysisResponse(BaseModel):
    classification: str
    confidence: float = Field(ge=0.0, le=1.0)
    explanation: str
    recommended_action: str


__all__ = [
    "UserBase",
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "Token",
    "TokenData",
    "EventCreate",
    "EventResponse",
    "AIAnalysisResponse",
]
