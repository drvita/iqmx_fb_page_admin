from collections.abc import Mapping

from src.application.dto import (
    AIConfigDTO,
    AIReportDTO,
    ForbiddenPageAccessError,
    PageNotFoundError,
)
from src.domain.entities import AIReport, utc_now
from src.domain.ports import AIInsightsContext, AIInsightsGateway, UnitOfWork
from src.domain.value_objects import AIProviderType


def _to_report_dto(report: AIReport) -> AIReportDTO:
    return AIReportDTO(
        id=report.id or 0,
        page_id=report.page_id,
        provider=report.provider,
        executive_summary=report.executive_summary,
        key_findings=list(report.key_findings),
        recommendations=list(report.recommendations),
        created_at=report.created_at,
    )


class GenerateAIReportUseCase:
    """Generate and persist a strategic AI report without storing BYOK keys."""

    def __init__(
        self,
        uow: UnitOfWork,
        gateways: Mapping[AIProviderType, AIInsightsGateway],
    ) -> None:
        self._uow = uow
        self._gateways = gateways

    def execute(
        self,
        user_id: int,
        page_id: int,
        ai_config: AIConfigDTO,
    ) -> AIReportDTO:
        gateway = self._gateways.get(ai_config.provider)
        if gateway is None:
            raise ValueError(f"Unsupported AI provider: {ai_config.provider.value}")

        with self._uow:
            page = self._uow.pages.get_by_id(page_id)
            if page is None:
                raise PageNotFoundError(f"Page {page_id} not found")
            if page.user_id != user_id:
                raise ForbiddenPageAccessError("Access denied to this page")

            posts = self._uow.posts.list_by_page(page_id, limit=20)
            alerts = self._uow.alerts.list_by_page(page_id)

            context = AIInsightsContext(
                page_name=page.name,
                platform=page.platform,
                followers=page.followers,
                followers_change=page.followers_change,
                reach=page.reach,
                reach_change=page.reach_change,
                engagement=page.engagement,
                engagement_change=page.engagement_change,
                new_posts_count=page.new_posts_count,
                alerts=alerts,
                posts=posts,
            )

            result = gateway.generate_insights(context, api_key=ai_config.api_key)

            report = self._uow.reports.save(
                AIReport(
                    id=None,
                    page_id=page_id,
                    user_id=user_id,
                    provider=result.provider,
                    executive_summary=result.executive_summary,
                    key_findings=list(result.key_findings),
                    recommendations=list(result.recommendations),
                    created_at=utc_now(),
                )
            )
            self._uow.commit()
            return _to_report_dto(report)

    def list_reports(self, user_id: int, page_id: int) -> list[AIReportDTO]:
        with self._uow:
            page = self._uow.pages.get_by_id(page_id)
            if page is None:
                raise PageNotFoundError(f"Page {page_id} not found")
            if page.user_id != user_id:
                raise ForbiddenPageAccessError("Access denied to this page")
            return [_to_report_dto(r) for r in self._uow.reports.list_by_page(page_id)]
