from fastapi import FastAPI

from backend.routers.events import router as events_router
from backend.routers.alerts import router as alerts_router
from backend.routers.ai_analysis import router as ai_analysis_router
from backend.routers.incidents import router as incidents_router


app = FastAPI(
    title="AI SOC Platform",
    description="AI-powered Security Operations Center platform",
    version="1.0.0"
)


# Register API routers
app.include_router(events_router)
app.include_router(alerts_router)
app.include_router(ai_analysis_router)
app.include_router(incidents_router)


@app.get("/")
def root():
    return {
        "message": "AI SOC Platform API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }