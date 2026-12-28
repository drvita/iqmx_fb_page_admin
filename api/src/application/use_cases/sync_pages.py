from datetime import UTC, datetime, timedelta

from src.application.dto import PageSummaryDTO, SyncResultDTO
from src.domain.entities import SocialPage, SocialPost, utc_now
from src.domain.ports import SocialPlatformGateway, UnitOfWork
from src.domain.services import MetricEvaluator


def _calc_pct_change(previous: int, current: int) -> float:
    if previous > 0 and current > 0:
        return round(((current - previous) / previous) * 100.0, 1)
    return 0.0


def _ensure_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def to_page_summary(page: SocialPage) -> PageSummaryDTO:
    return PageSummaryDTO(
        id=page.id or 0,
        platform=page.platform,
        external_page_id=page.external_page_id,
        name=page.name,
        category=page.category,
        followers=page.followers,
        followers_change=page.followers_change,
        reach=page.reach,
        reach_change=page.reach_change,
        engagement=page.engagement,
        engagement_change=page.engagement_change,
        new_posts_count=page.new_posts_count,
        new_posts_change=page.new_posts_change,
        last_sync_at=page.last_sync_at,
    )


class SyncPagesUseCase:
    """Fetch pages/posts from SocialPlatformGateway, persist, and evaluate alerts."""

    def __init__(
        self,
        uow: UnitOfWork,
        social_gateway: SocialPlatformGateway,
        evaluator: MetricEvaluator,
    ) -> None:
        self._uow = uow
        self._social_gateway = social_gateway
        self._evaluator = evaluator

    def execute(
        self,
        user_id: int,
        *,
        access_token: str | None = None,
        days: int = 28,
        now: datetime | None = None,
    ) -> SyncResultDTO:
        reference_time = _ensure_utc(now) or utc_now()
        cutoff = reference_time - timedelta(days=days)

        fetched_pages = self._social_gateway.fetch_pages_and_posts(
            access_token=access_token,
            days=days,
        )

        synced_summaries: list[PageSummaryDTO] = []
        total_posts = 0
        total_alerts = 0

        with self._uow:
            for item in fetched_pages:
                existing = self._uow.pages.get_by_external_id(
                    user_id=user_id,
                    platform=item.platform,
                    external_page_id=item.external_page_id,
                )

                recent_post_count = 0
                for post_data in item.posts:
                    created = _ensure_utc(post_data.created_time)
                    if created is not None and created >= cutoff:
                        recent_post_count += 1

                if existing is None:
                    page = SocialPage(
                        id=None,
                        user_id=user_id,
                        platform=item.platform,
                        external_page_id=item.external_page_id,
                        name=item.name,
                        category=item.category,
                        access_token=item.access_token,
                        followers=item.followers,
                        followers_change=0.0,
                        reach=item.reach,
                        reach_change=0.0,
                        engagement=item.engagement,
                        engagement_change=0.0,
                        new_posts_count=recent_post_count,
                        new_posts_change=0,
                        last_sync_at=reference_time,
                        created_at=reference_time,
                    )
                else:
                    existing.name = item.name
                    existing.category = item.category or existing.category
                    if item.access_token is not None:
                        existing.access_token = item.access_token
                    existing.followers_change = _calc_pct_change(existing.followers, item.followers)
                    existing.reach_change = _calc_pct_change(existing.reach, item.reach)
                    existing.engagement_change = _calc_pct_change(
                        existing.engagement, item.engagement
                    )
                    existing.new_posts_change = recent_post_count - existing.new_posts_count
                    existing.followers = item.followers
                    existing.reach = item.reach
                    existing.engagement = item.engagement
                    existing.new_posts_count = recent_post_count
                    existing.last_sync_at = reference_time
                    page = existing

                saved_page = self._uow.pages.save(page)
                assert saved_page.id is not None

                saved_posts: list[SocialPost] = []
                for post_data in item.posts:
                    existing_post = self._uow.posts.get_by_page_and_external_id(
                        saved_page.id, post_data.external_post_id
                    )
                    post_entity = SocialPost(
                        id=existing_post.id if existing_post else None,
                        page_id=saved_page.id,
                        external_post_id=post_data.external_post_id,
                        message=post_data.message,
                        created_time=_ensure_utc(post_data.created_time),
                        is_published=post_data.is_published,
                        full_picture=post_data.full_picture,
                        reactions_count=post_data.reactions_count,
                        comments_count=post_data.comments_count,
                        shares_count=post_data.shares_count,
                        ai_observations=existing_post.ai_observations if existing_post else None,
                    )
                    saved_posts.append(self._uow.posts.save(post_entity))
                    total_posts += 1

                alerts = self._evaluator.evaluate_page(
                    saved_page,
                    saved_posts,
                    now=reference_time,
                )
                saved_alerts = self._uow.alerts.replace_for_page(saved_page.id, alerts)
                total_alerts += len(saved_alerts)
                synced_summaries.append(to_page_summary(saved_page))

            self._uow.commit()

        return SyncResultDTO(
            synced_pages=len(synced_summaries),
            synced_posts=total_posts,
            alerts_generated=total_alerts,
            pages=synced_summaries,
        )
