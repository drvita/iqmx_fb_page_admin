from pathlib import Path

import pytest

from src.application.dto import (
    AIConfigDTO,
    ForbiddenPageAccessError,
    MissingAPIKeyError,
    PageNotFoundError,
)
from src.application.use_cases import (
    GenerateAIReportUseCase,
    GetPageDashboardUseCase,
    SyncPagesUseCase,
)
from src.domain.entities import User
from src.domain.services import MetricEvaluator
from src.domain.value_objects import AIProviderType
from src.infrastructure.ai import build_ai_gateways
from src.infrastructure.persistence import (
    Base,
    SQLAlchemyUnitOfWork,
    build_engine,
    build_session_factory,
)
from src.infrastructure.social import DemoSocialGateway


def _setup_uow(tmp_path: Path) -> tuple[SQLAlchemyUnitOfWork, int, int]:
    engine = build_engine(f"sqlite:///{tmp_path / 'uc.sqlite'}", "sqlite")
    Base.metadata.create_all(engine)
    uow = SQLAlchemyUnitOfWork(build_session_factory(engine))
    with uow:
        u1 = uow.users.save(
            User(id=None, external_id="demo-1", provider="demo", name="Demo 1", is_demo=True)
        )
        u2 = uow.users.save(
            User(id=None, external_id="demo-2", provider="demo", name="Demo 2", is_demo=True)
        )
        uow.commit()
        assert u1.id is not None and u2.id is not None
        return uow, u1.id, u2.id


def test_sync_dashboard_and_ai_report_offline(tmp_path: Path) -> None:
    uow, user_id, other_user_id = _setup_uow(tmp_path)
    evaluator = MetricEvaluator()
    sync_uc = SyncPagesUseCase(uow, DemoSocialGateway(), evaluator)
    dashboard_uc = GetPageDashboardUseCase(uow, evaluator)
    report_uc = GenerateAIReportUseCase(uow, build_ai_gateways())

    sync_result = sync_uc.execute(user_id)
    assert sync_result.synced_pages == 2
    assert sync_result.synced_posts >= 9

    page_id = sync_result.pages[0].id
    dashboard = dashboard_uc.execute(user_id, page_id)
    assert dashboard.page.name == "Pulse Coffee Roasters"
    assert len(dashboard.posts) >= 4
    assert all(p.rating_label for p in dashboard.posts)

    # Generate mock report (ensure no BYOK key is persisted anywhere)
    report = report_uc.execute(
        user_id,
        page_id,
        AIConfigDTO(provider=AIProviderType.MOCK, api_key="secret-should-not-persist"),
    )
    assert report.provider == AIProviderType.MOCK
    assert "secret-should-not-persist" not in report.executive_summary
    assert len(report.recommendations) == 3

    listed = report_uc.list_reports(user_id, page_id)
    assert len(listed) == 1

    # Another user cannot read dashboard, list reports, or generate reports for this page
    with pytest.raises(ForbiddenPageAccessError):
        dashboard_uc.execute(other_user_id, page_id)
    with pytest.raises(ForbiddenPageAccessError):
        report_uc.list_reports(other_user_id, page_id)
    with pytest.raises(ForbiddenPageAccessError):
        report_uc.execute(other_user_id, page_id, AIConfigDTO(provider=AIProviderType.MOCK))

    # Non-existent page raises PageNotFoundError
    with pytest.raises(PageNotFoundError):
        dashboard_uc.execute(user_id, 99999)

    # Missing API key propagates cleanly for real AI provider without default env key
    with pytest.raises(MissingAPIKeyError):
        report_uc.execute(user_id, page_id, AIConfigDTO(provider=AIProviderType.GEMINI))

    # AIConfigDTO repr must never expose BYOK api_key
    cfg = AIConfigDTO(provider=AIProviderType.OPENAI, api_key="sk-secret-repr-test")
    assert "sk-secret-repr-test" not in repr(cfg)


def test_multi_user_demo_sync_is_isolated(tmp_path: Path) -> None:
    uow, user_a, user_b = _setup_uow(tmp_path)
    evaluator = MetricEvaluator()
    sync_uc = SyncPagesUseCase(uow, DemoSocialGateway(), evaluator)
    dashboard_uc = GetPageDashboardUseCase(uow, evaluator)

    res_a = sync_uc.execute(user_a)
    res_b = sync_uc.execute(user_b)

    dash_a = dashboard_uc.execute(user_a, res_a.pages[0].id)
    dash_b = dashboard_uc.execute(user_b, res_b.pages[0].id)

    assert len(dash_a.posts) == 5
    assert len(dash_b.posts) == 5
    assert dash_a.page.id != dash_b.page.id
