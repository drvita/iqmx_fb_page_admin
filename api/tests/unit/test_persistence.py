from datetime import UTC, datetime
from pathlib import Path

from fastapi.testclient import TestClient

from src.domain.entities import AIReport, MetricAlert, SocialPage, SocialPost, User
from src.domain.value_objects import AIProviderType, AlertSeverity, SocialPlatform
from src.infrastructure.persistence import (
    Base,
    SQLAlchemyUnitOfWork,
    build_engine,
    build_session_factory,
    normalize_database_url,
)
from src.interfaces.config import Settings
from src.interfaces.main import create_app


def test_normalize_database_url_multi_engine() -> None:
    assert normalize_database_url("postgres://u:p@h/db", "postgres") == (
        "postgresql+psycopg://u:p@h/db"
    )
    assert normalize_database_url("postgresql://u:p@h/db", "postgres") == (
        "postgresql+psycopg://u:p@h/db"
    )
    assert normalize_database_url("mysql://u:p@h/db", "mysql") == "mysql+pymysql://u:p@h/db"
    assert (
        normalize_database_url("sqlite:///./pulseboard.sqlite", "sqlite")
        == "sqlite:///./pulseboard.sqlite"
    )


def test_unit_of_work_persists_all_entities(tmp_path: Path) -> None:
    db_file = tmp_path / "test_uow.sqlite"
    engine = build_engine(f"sqlite:///{db_file}", "sqlite")
    Base.metadata.create_all(engine)
    session_factory = build_session_factory(engine)
    uow = SQLAlchemyUnitOfWork(session_factory)
    now = datetime(2026, 12, 28, 12, 0, tzinfo=UTC)

    with uow:
        user = uow.users.save(
            User(
                id=None,
                external_id="demo-user-1",
                provider="demo",
                name="Evaluador Demo",
                email="demo@pulseboard.ai",
                is_demo=True,
                created_at=now,
            )
        )
        assert user.id is not None

        page = uow.pages.save(
            SocialPage(
                id=None,
                user_id=user.id,
                platform=SocialPlatform.FACEBOOK,
                external_page_id="fb-100",
                name="Pulse Coffee Roasters",
                category="Cafe",
                followers=1200,
                reach=5400,
                engagement=380,
                last_sync_at=now,
            )
        )
        assert page.id is not None

        post = uow.posts.save(
            SocialPost(
                id=None,
                page_id=page.id,
                external_post_id="fb-post-100",
                message="Nuevo tueste de origen",
                created_time=now,
                reactions_count=40,
                comments_count=8,
                shares_count=5,
            )
        )
        assert post.id is not None

        alerts = uow.alerts.replace_for_page(
            page.id,
            [
                MetricAlert(
                    id=None,
                    page_id=page.id,
                    code="low_posting_frequency",
                    alert_type=AlertSeverity.WARNING,
                    title="Baja frecuencia",
                    message="Publica con mayor frecuencia",
                    metric="posts",
                    created_at=now,
                )
            ],
        )
        assert len(alerts) == 1

        report = uow.reports.save(
            AIReport(
                id=None,
                page_id=page.id,
                user_id=user.id,
                provider=AIProviderType.MOCK,
                executive_summary="Buen ritmo de engagement.",
                key_findings=["Interacción sobre media"],
                recommendations=["Publicar reels educativos"],
                created_at=now,
            )
        )
        assert report.id is not None
        uow.commit()

    with uow:
        fetched_user = uow.users.get_by_external_id("demo", "demo-user-1")
        assert fetched_user is not None and fetched_user.id is not None
        pages = uow.pages.list_by_user(fetched_user.id)
        assert len(pages) == 1 and pages[0].id is not None
        assert len(uow.posts.list_by_page(pages[0].id)) == 1
        assert len(uow.alerts.list_by_page(pages[0].id)) == 1
        reports = uow.reports.list_by_page(pages[0].id)
        assert len(reports) == 1
        assert reports[0].provider == AIProviderType.MOCK

    engine.dispose()


def test_health_endpoint_reports_ok(tmp_path: Path) -> None:
    db_file = tmp_path / "health.sqlite"
    settings = Settings(
        database_type="sqlite",
        database_url=f"sqlite:///{db_file}",
        social_provider="demo",
        ai_provider=AIProviderType.MOCK,
    )
    app = create_app(settings)
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "connected"
    assert body["social_provider"] == "demo"
    assert body["ai_provider"] == "mock"
