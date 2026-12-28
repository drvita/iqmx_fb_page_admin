from datetime import datetime

from src.application.dto import (
    AlertDTO,
    DashboardDTO,
    ForbiddenPageAccessError,
    PageNotFoundError,
    PostWithRatingDTO,
)
from src.application.use_cases.sync_pages import to_page_summary
from src.domain.ports import UnitOfWork
from src.domain.services import MetricEvaluator


class GetPageDashboardUseCase:
    """Load page KPIs, evaluated alerts, and rated recent posts for the owner."""

    def __init__(self, uow: UnitOfWork, evaluator: MetricEvaluator) -> None:
        self._uow = uow
        self._evaluator = evaluator

    def execute(
        self,
        user_id: int,
        page_id: int,
        *,
        post_limit: int = 20,
        now: datetime | None = None,
    ) -> DashboardDTO:
        with self._uow:
            page = self._uow.pages.get_by_id(page_id)
            if page is None:
                raise PageNotFoundError(f"Page {page_id} not found")
            if page.user_id != user_id:
                raise ForbiddenPageAccessError("Access denied to this page")

            posts = self._uow.posts.list_by_page(page_id, limit=post_limit)
            alerts = self._uow.alerts.list_by_page(page_id)
            if not alerts:
                alerts = self._evaluator.evaluate_page(page, posts, now=now)

            rated_posts = []
            for post in posts:
                rating = self._evaluator.calculate_post_rating(post, page.followers, now=now)
                rated_posts.append(
                    PostWithRatingDTO(
                        id=post.id or 0,
                        external_post_id=post.external_post_id,
                        message=post.message,
                        created_time=post.created_time,
                        is_published=post.is_published,
                        full_picture=post.full_picture,
                        reactions_count=post.reactions_count,
                        comments_count=post.comments_count,
                        shares_count=post.shares_count,
                        total_interactions=post.total_interactions,
                        rating_label=rating.label,
                        rating_status=rating.status,
                        ai_observations=post.ai_observations,
                    )
                )

            alert_dtos = [
                AlertDTO(
                    id=alert.id,
                    code=alert.code,
                    type=alert.alert_type,
                    title=alert.title,
                    message=alert.message,
                    metric=alert.metric,
                )
                for alert in alerts
            ]

            return DashboardDTO(
                page=to_page_summary(page),
                alerts=alert_dtos,
                posts=rated_posts,
            )
