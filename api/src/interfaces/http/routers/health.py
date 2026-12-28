from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from src.infrastructure.persistence import check_database_health

router = APIRouter(tags=["health"])


@router.get("/api/health")
def health_check(request: Request) -> JSONResponse:
    """Report API, database, social provider and AI provider health status."""
    container = request.app.state.container
    db_ok = check_database_health(container.engine)
    payload = {
        "status": "ok" if db_ok else "degraded",
        "database": "connected" if db_ok else "disconnected",
        "social_provider": container.settings.social_provider,
        "ai_provider": container.settings.ai_provider.value,
    }
    code = status.HTTP_200_OK if db_ok else status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(status_code=code, content=payload)
