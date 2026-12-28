from dataclasses import dataclass, field
from datetime import datetime

from src.domain.value_objects import (
    AIProviderType,
    AlertSeverity,
    PostRatingStatus,
    SocialPlatform,
)


class ApplicationError(Exception):
    """Base application-layer error."""


class PageNotFoundError(ApplicationError):
    """Raised when a requested social page does not exist."""


class ForbiddenPageAccessError(ApplicationError):
    """Raised when a user tries to access a page owned by someone else."""


class MissingAPIKeyError(ApplicationError):
    """Raised when a real AI provider is requested without an API key."""


@dataclass(frozen=True, slots=True)
class SyncResultDTO:
    synced_pages: int
    synced_posts: int
    alerts_generated: int
    pages: list["PageSummaryDTO"]


@dataclass(frozen=True, slots=True)
class PageSummaryDTO:
    id: int
    platform: SocialPlatform
    external_page_id: str
    name: str
    category: str | None
    followers: int
    followers_change: float
    reach: int
    reach_change: float
    engagement: int
    engagement_change: float
    new_posts_count: int
    new_posts_change: int
    last_sync_at: datetime | None


@dataclass(frozen=True, slots=True)
class AlertDTO:
    id: int | None
    code: str
    type: AlertSeverity
    title: str
    message: str
    metric: str


@dataclass(frozen=True, slots=True)
class PostWithRatingDTO:
    id: int
    external_post_id: str
    message: str | None
    created_time: datetime | None
    is_published: bool
    full_picture: str | None
    reactions_count: int
    comments_count: int
    shares_count: int
    total_interactions: int
    rating_label: str
    rating_status: PostRatingStatus
    ai_observations: str | None


@dataclass(frozen=True, slots=True)
class DashboardDTO:
    page: PageSummaryDTO
    alerts: list[AlertDTO]
    posts: list[PostWithRatingDTO]


@dataclass(frozen=True, slots=True)
class AIReportDTO:
    id: int
    page_id: int
    provider: AIProviderType
    executive_summary: str
    key_findings: list[str]
    recommendations: list[str]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class AIConfigDTO:
    provider: AIProviderType
    api_key: str | None = field(default=None, repr=False)
