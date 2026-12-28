from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.infrastructure.logging import install_sanitizing_log_filter
from src.interfaces.config import Settings
from src.interfaces.container import build_container
from src.interfaces.http.routers.auth import router as auth_router
from src.interfaces.http.routers.health import router as health_router
from src.interfaces.http.routers.pages import router as pages_router
from src.interfaces.http.routers.reports import router as reports_router


def _configure_logging() -> None:
    install_sanitizing_log_filter()


def create_app(settings: Settings | None = None) -> FastAPI:
    """FastAPI application factory with strict CORS and sanitized logging."""
    _configure_logging()
    container = build_container(settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.container = container
        yield
        container.engine.dispose()

    app = FastAPI(
        title=container.settings.app_name,
        version="1.0.0",
        lifespan=lifespan,
    )
    app.state.container = container

    app.add_middleware(
        CORSMiddleware,
        allow_origins=container.settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=[
            "Authorization",
            "Content-Type",
            "X-AI-Provider",
            "X-AI-Api-Key",
        ],
    )

    app.include_router(health_router)
    app.include_router(auth_router)
    app.include_router(pages_router)
    app.include_router(reports_router)
    return app


app = create_app()
