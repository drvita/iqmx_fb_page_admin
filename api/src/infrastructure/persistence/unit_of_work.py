from sqlalchemy.orm import Session, sessionmaker

from src.infrastructure.persistence.repositories import (
    SQLAlchemyAlertRepository,
    SQLAlchemyPageRepository,
    SQLAlchemyPostRepository,
    SQLAlchemyReportRepository,
    SQLAlchemyUserRepository,
)


class SQLAlchemyUnitOfWork:
    """Unit of Work wrapping a SQLAlchemy 2.0 session and all repositories."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory
        self._session: Session | None = None

    def __enter__(self) -> "SQLAlchemyUnitOfWork":
        self._session = self._session_factory()
        self.users = SQLAlchemyUserRepository(self._session)
        self.pages = SQLAlchemyPageRepository(self._session)
        self.posts = SQLAlchemyPostRepository(self._session)
        self.alerts = SQLAlchemyAlertRepository(self._session)
        self.reports = SQLAlchemyReportRepository(self._session)
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        if self._session is None:
            return
        try:
            if exc_type is not None:
                self._session.rollback()
        finally:
            self._session.close()
            self._session = None

    def commit(self) -> None:
        if self._session is not None:
            self._session.commit()

    def rollback(self) -> None:
        if self._session is not None:
            self._session.rollback()
