from fastapi import FastAPI

from app.core.config import settings
from app.routes.tasks import router as tasks_router

# Create the FastAPI application.
app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
)


# Register API routers.
app.include_router(tasks_router)


# Root endpoint.
@app.get("/")
def root():
    return {
        "message": "Welcome to OpsBoard API",
        "application": "OpsBoard",
        "version": settings.APP_VERSION,
        "status": "running",
    }


# Health check endpoint.
@app.get("/api/v1/health")
def health_check():
    return {
        "status": "healthy",
        "service": "opsboard-backend",
    }
