from datetime import UTC, datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from src.domain.entities import AIReport, MetricAlert, SocialPage, SocialPost, User
from src.domain.value_objects import AIProviderType, AlertSeverity, SocialPlatform
from src.infrastructure.persistence.models import (
    AIReportModel,
    MetricAlertModel,
    SocialPageModel,
    SocialPostModel,
    UserModel,
)


def _as_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _to_user(model: UserModel) -> User:
    return User(
        id=model.id,
        external_id=model.external_id,
        provider=model.provider,
        name=model.name,
        email=model.email,
        password_hash=model.password_hash,
        is_demo=model.is_demo,
        created_at=_as_utc(model.created_at) or datetime.now(UTC),
    )


def _to_page(model: SocialPageModel) -> SocialPage:
    return SocialPage(
        id=model.id,
        user_id=model.user_id,
        platform=SocialPlatform(model.platform),
        external_page_id=model.external_page_id,
        name=model.name,
        category=model.category,
        access_token=model.access_token,
        followers=model.followers,
        followers_change=model.followers_change,
        reach=model.reach,
        reach_change=model.reach_change,
        engagement=model.engagement,
        engagement_change=model.engagement_change,
        new_posts_count=model.new_posts_count,
        new_posts_change=model.new_posts_change,
        last_sync_at=_as_utc(model.last_sync_at),
        created_at=_as_utc(model.created_at) or datetime.now(UTC),
    )


def _to_post(model: SocialPostModel) -> SocialPost:
    return SocialPost(
        id=model.id,
        page_id=model.page_id,
        external_post_id=model.external_post_id,
        message=model.message,
        created_time=_as_utc(model.created_time),
        is_published=model.is_published,
        full_picture=model.full_picture,
        reactions_count=model.reactions_count,
        comments_count=model.comments_count,
        shares_count=model.shares_count,
        ai_observations=model.ai_observations,
    )


def _to_alert(model: MetricAlertModel) -> MetricAlert:
    return MetricAlert(
        id=model.id,
        page_id=model.page_id,
        code=model.code,
        alert_type=AlertSeverity(model.alert_type),
        title=model.title,
        message=model.message,
        metric=model.metric,
        created_at=_as_utc(model.created_at) or datetime.now(UTC),
    )


def _to_report(model: AIReportModel) -> AIReport:
    return AIReport(
        id=model.id,
        page_id=model.page_id,
        user_id=model.user_id,
        provider=AIProviderType(model.provider),
        executive_summary=model.executive_summary,
        key_findings=list(model.key_findings or []),
        recommendations=list(model.recommendations or []),
        created_at=_as_utc(model.created_at) or datetime.now(UTC),
    )


class SQLAlchemyUserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, user_id: int) -> User | None:
        model = self._session.get(UserModel, user_id)
        return _to_user(model) if model else None

    def get_by_external_id(self, provider: str, external_id: str) -> User | None:
        stmt = select(UserModel).where(
            UserModel.provider == provider,
            UserModel.external_id == external_id,
        )
        model = self._session.execute(stmt).scalar_one_or_none()
        return _to_user(model) if model else None

    def save(self, user: User) -> User:
        if user.id is not None:
            model = self._session.get(UserModel, user.id)
        else:
            model = None

        if model is None:
            model = UserModel(
                external_id=user.external_id,
                provider=user.provider,
                name=user.name,
                email=user.email,
                password_hash=user.password_hash,
                is_demo=user.is_demo,
                created_at=user.created_at,
            )
            self._session.add(model)
        else:
            model.name = user.name
            model.email = user.email
            model.password_hash = user.password_hash
            model.is_demo = user.is_demo

        self._session.flush()
        return _to_user(model)


class SQLAlchemyPageRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, page_id: int) -> SocialPage | None:
        model = self._session.get(SocialPageModel, page_id)
        return _to_page(model) if model else None

    def get_by_external_id(
        self,
        user_id: int,
        platform: SocialPlatform,
        external_page_id: str,
    ) -> SocialPage | None:
        stmt = select(SocialPageModel).where(
            SocialPageModel.user_id == user_id,
            SocialPageModel.platform == platform.value,
            SocialPageModel.external_page_id == external_page_id,
        )
        model = self._session.execute(stmt).scalar_one_or_none()
        return _to_page(model) if model else None

    def list_by_user(self, user_id: int) -> list[SocialPage]:
        stmt = (
            select(SocialPageModel)
            .where(SocialPageModel.user_id == user_id)
            .order_by(SocialPageModel.id.asc())
        )
        return [_to_page(m) for m in self._session.execute(stmt).scalars().all()]

    def save(self, page: SocialPage) -> SocialPage:
        model = self._session.get(SocialPageModel, page.id) if page.id is not None else None
        if model is None:
            model = SocialPageModel(
                user_id=page.user_id,
                platform=page.platform.value,
                external_page_id=page.external_page_id,
                name=page.name,
                category=page.category,
                access_token=page.access_token,
                followers=page.followers,
                followers_change=page.followers_change,
                reach=page.reach,
                reach_change=page.reach_change,
                engagement=page.engagement,
                engagement_change=page.engagement_change,
                new_posts_count=page.new_posts_count,
                new_posts_change=page.new_posts_change,
                last_sync_at=page.last_sync_at,
                created_at=page.created_at,
            )
            self._session.add(model)
        else:
            model.name = page.name
            model.category = page.category
            model.access_token = page.access_token
            model.followers = page.followers
            model.followers_change = page.followers_change
            model.reach = page.reach
            model.reach_change = page.reach_change
            model.engagement = page.engagement
            model.engagement_change = page.engagement_change
            model.new_posts_count = page.new_posts_count
            model.new_posts_change = page.new_posts_change
            model.last_sync_at = page.last_sync_at

        self._session.flush()
        return _to_page(model)


class SQLAlchemyPostRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_page_and_external_id(
        self, page_id: int, external_post_id: str
    ) -> SocialPost | None:
        stmt = select(SocialPostModel).where(
            SocialPostModel.page_id == page_id,
            SocialPostModel.external_post_id == external_post_id,
        )
        model = self._session.execute(stmt).scalar_one_or_none()
        return _to_post(model) if model else None

    def list_by_page(self, page_id: int, *, limit: int = 20) -> list[SocialPost]:
        stmt = (
            select(SocialPostModel)
            .where(SocialPostModel.page_id == page_id)
            .order_by(SocialPostModel.created_time.desc(), SocialPostModel.id.desc())
            .limit(limit)
        )
        return [_to_post(m) for m in self._session.execute(stmt).scalars().all()]

    def save(self, post: SocialPost) -> SocialPost:
        model = self._session.get(SocialPostModel, post.id) if post.id is not None else None
        if model is None:
            model = self._session.execute(
                select(SocialPostModel).where(
                    SocialPostModel.page_id == post.page_id,
                    SocialPostModel.external_post_id == post.external_post_id,
                )
            ).scalar_one_or_none()

        if model is None:
            model = SocialPostModel(
                page_id=post.page_id,
                external_post_id=post.external_post_id,
                message=post.message,
                created_time=post.created_time,
                is_published=post.is_published,
                full_picture=post.full_picture,
                reactions_count=post.reactions_count,
                comments_count=post.comments_count,
                shares_count=post.shares_count,
                ai_observations=post.ai_observations,
            )
            self._session.add(model)
        else:
            model.message = post.message
            model.is_published = post.is_published
            model.full_picture = post.full_picture
            model.reactions_count = post.reactions_count
            model.comments_count = post.comments_count
            model.shares_count = post.shares_count
            if post.ai_observations is not None:
                model.ai_observations = post.ai_observations

        self._session.flush()
        return _to_post(model)


class SQLAlchemyAlertRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_by_page(self, page_id: int) -> list[MetricAlert]:
        stmt = (
            select(MetricAlertModel)
            .where(MetricAlertModel.page_id == page_id)
            .order_by(MetricAlertModel.id.asc())
        )
        return [_to_alert(m) for m in self._session.execute(stmt).scalars().all()]

    def replace_for_page(self, page_id: int, alerts: list[MetricAlert]) -> list[MetricAlert]:
        self._session.execute(delete(MetricAlertModel).where(MetricAlertModel.page_id == page_id))
        models = [
            MetricAlertModel(
                page_id=page_id,
                code=alert.code,
                alert_type=alert.alert_type.value,
                title=alert.title,
                message=alert.message,
                metric=alert.metric,
                created_at=alert.created_at,
            )
            for alert in alerts
        ]
        self._session.add_all(models)
        self._session.flush()
        return [_to_alert(model) for model in models]


class SQLAlchemyReportRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def list_by_page(self, page_id: int) -> list[AIReport]:
        stmt = (
            select(AIReportModel)
            .where(AIReportModel.page_id == page_id)
            .order_by(AIReportModel.created_at.desc(), AIReportModel.id.desc())
        )
        return [_to_report(m) for m in self._session.execute(stmt).scalars().all()]

    def save(self, report: AIReport) -> AIReport:
        model = AIReportModel(
            page_id=report.page_id,
            user_id=report.user_id,
            provider=report.provider.value,
            executive_summary=report.executive_summary,
            key_findings=list(report.key_findings),
            recommendations=list(report.recommendations),
            created_at=report.created_at,
        )
        self._session.add(model)
        self._session.flush()
        return _to_report(model)
