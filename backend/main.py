from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import Base, engine
from backend.models.user import User

from backend.routers.events import router as events_router
from backend.routers.alerts import router as alerts_router
from backend.routers.ai_analysis import router as ai_analysis_router
from backend.routers.incidents import router as incidents_router

from backend.auth.router import router as auth_router


# ---------------------------------------------------------------------------
# Database initialization
# ---------------------------------------------------------------------------

Base.metadata.create_all(bind=engine)


# ---------------------------------------------------------------------------
# FastAPI application
# ---------------------------------------------------------------------------

app = FastAPI(
    title="AI SOC Platform",
    description="AI-powered Security Operations Center platform",
    version="1.0.0",
)


# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

app.include_router(auth_router)


# ---------------------------------------------------------------------------
# SOC API routers
# ---------------------------------------------------------------------------

app.include_router(events_router)
app.include_router(alerts_router)
app.include_router(ai_analysis_router)
app.include_router(incidents_router)


# ---------------------------------------------------------------------------
# Root
# ---------------------------------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "AI SOC Platform API is running"
    }


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }