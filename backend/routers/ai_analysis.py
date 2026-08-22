from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.auth.dependencies import require_viewer
from backend.database import get_db
from backend.models import AIAnalysis


router = APIRouter(
    prefix="/api/v1/ai-analysis",
    tags=["AI Analysis"]
)


@router.get("/", dependencies=[Depends(require_viewer)])
def get_ai_analyses(db: Session = Depends(get_db)):
    return db.query(AIAnalysis).all()