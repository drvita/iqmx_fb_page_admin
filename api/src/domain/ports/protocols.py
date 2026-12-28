from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from src.domain.entities import AIReport, MetricAlert, SocialPage, SocialPost, User
from src.domain.value_objects import AIProviderType, SocialPlatform


@dataclass(frozen=True, slots=True)
class FetchedPostData:
    external_post_id: str
    message: str | None
    created_time: datetime | None
    is_published: bool
    full_picture: str | None
    reactions_count: int
    comments_count: int
    shares_count: int


@dataclass(frozen=True, slots=True)
class FetchedPageData:
    platform: SocialPlatform
    external_page_id: str
    name: str
    category: str | None
    access_token: str | None
    followers: int
    reach: int
    engagement: int
    posts: list[FetchedPostData]


@dataclass(frozen=True, slots=True)
class SocialUserProfile:
    external_id: str
    name: str
    email: str | None = None
    access_token: str | None = None


@dataclass(frozen=True, slots=True)
class AIInsightsContext:
    page_name: str
    platform: SocialPlatform
    followers: int
    followers_change: float
    reach: int
    reach_change: float
    engagement: int
    engagement_change: float
    new_posts_count: int
    alerts: list[MetricAlert]
    posts: list[SocialPost]


@dataclass(frozen=True, slots=True)
class AIInsightsResult:
    provider: AIProviderType
    executive_summary: str
    key_findings: list[str]
    recommendations: list[str]


class SocialPlatformGateway(Protocol):
    """Port for social platform integrations (Demo, Meta Graph API, future Instagram/LinkedIn)."""

    def verify_user_token(self, access_token: str) -> SocialUserProfile | None: ...

    def exchange_long_lived_token(self, short_lived_token: str) -> str: ...

    def fetch_pages_and_posts(
        self,
        access_token: str | None = None,
        *,
        days: int = 28,
    ) -> list[FetchedPageData]: ...


class AIInsightsGateway(Protocol):
    """Port for strategic AI insight providers (Mock, Gemini, OpenAI BYOK)."""

    def generate_insights(
        self,
        context: AIInsightsContext,
        *,
        api_key: str | None = None,
    ) -> AIInsightsResult: ...


class UserRepository(Protocol):
    def get_by_id(self, user_id: int) -> User | None: ...

    def get_by_external_id(self, provider: str, external_id: str) -> User | None: ...

    def save(self, user: User) -> User: ...


class PageRepository(Protocol):
    def get_by_id(self, page_id: int) -> SocialPage | None: ...

    def get_by_external_id(
        self,
        user_id: int,
        platform: SocialPlatform,
        external_page_id: str,
    ) -> SocialPage | None: ...

    def list_by_user(self, user_id: int) -> list[SocialPage]: ...

    def save(self, page: SocialPage) -> SocialPage: ...


class PostRepository(Protocol):
    def get_by_page_and_external_id(
        self, page_id: int, external_post_id: str
    ) -> SocialPost | None: ...

    def list_by_page(self, page_id: int, *, limit: int = 20) -> list[SocialPost]: ...

    def save(self, post: SocialPost) -> SocialPost: ...


class AlertRepository(Protocol):
    def list_by_page(self, page_id: int) -> list[MetricAlert]: ...

    def replace_for_page(self, page_id: int, alerts: list[MetricAlert]) -> list[MetricAlert]: ...


class ReportRepository(Protocol):
    def list_by_page(self, page_id: int) -> list[AIReport]: ...

    def save(self, report: AIReport) -> AIReport: ...


class UnitOfWork(Protocol):
    users: UserRepository
    pages: PageRepository
    posts: PostRepository
    alerts: AlertRepository
    reports: ReportRepository

    def __enter__(self) -> "UnitOfWork": ...

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None: ...

    def commit(self) -> None: ...

    def rollback(self) -> None: ...
