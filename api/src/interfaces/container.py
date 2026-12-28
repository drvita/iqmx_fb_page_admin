from dataclasses import dataclass

from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

from src.infrastructure.persistence import (
    SQLAlchemyUnitOfWork,
    build_engine,
    build_session_factory,
)
from src.interfaces.config import Settings, get_settings


@dataclass
class Container:
    """Composition root wiring infrastructure and configuration."""

    settings: Settings
    engine: Engine
    session_factory: sessionmaker[Session]

    def uow(self) -> SQLAlchemyUnitOfWork:
        return SQLAlchemyUnitOfWork(self.session_factory)


def build_container(settings: Settings | None = None) -> Container:
    resolved_settings = settings or get_settings()
    engine = build_engine(resolved_settings.database_url, resolved_settings.database_type)
    session_factory = build_session_factory(engine)
    return Container(
        settings=resolved_settings,
        engine=engine,
        session_factory=session_factory,
    )
