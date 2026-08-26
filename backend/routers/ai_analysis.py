from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.auth.dependencies import require_viewer
from backend.database import get_db
from backend.models import AIAnalysis


router = APIRouter(
    prefix="/api/v1/ai-analysis",
    tags=["AI Analysis"]
)


@router.get("/", dependencies=[Depends(require_viewer)])
def get_ai_analyses(
    limit: int = Query(default=50, ge=1, le=500, description="Max number of AI analyses to return"),
    offset: int = Query(default=0, ge=0, description="Number of AI analyses to skip"),
    alert_id: int | None = Query(default=None, description="Filter by Alert ID"),
    db: Session = Depends(get_db),
):
    query = db.query(AIAnalysis)

    if alert_id is not None:
        query = query.filter(AIAnalysis.alert_id == alert_id)

    return query.order_by(AIAnalysis.created_at.desc(), AIAnalysis.id.desc()).offset(offset).limit(limit).all()