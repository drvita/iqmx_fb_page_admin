from dataclasses import dataclass, field
from datetime import UTC, datetime

from src.domain.value_objects import AIProviderType, AlertSeverity, SocialPlatform


def utc_now() -> datetime:
    """Return a timezone-aware UTC datetime."""
    return datetime.now(UTC)


@dataclass(slots=True)
class User:
    id: int | None
    external_id: str
    provider: str
    name: str
    email: str | None = None
    password_hash: str | None = None
    is_demo: bool = False
    created_at: datetime = field(default_factory=utc_now)


@dataclass(slots=True)
class SocialPage:
    id: int | None
    user_id: int
    platform: SocialPlatform
    external_page_id: str
    name: str
    category: str | None = None
    access_token: str | None = None
    followers: int = 0
    followers_change: float = 0.0
    reach: int = 0
    reach_change: float = 0.0
    engagement: int = 0
    engagement_change: float = 0.0
    new_posts_count: int = 0
    new_posts_change: int = 0
    last_sync_at: datetime | None = None
    created_at: datetime = field(default_factory=utc_now)


@dataclass(slots=True)
class SocialPost:
    id: int | None
    page_id: int
    external_post_id: str
    message: str | None
    created_time: datetime | None
    is_published: bool = True
    full_picture: str | None = None
    reactions_count: int = 0
    comments_count: int = 0
    shares_count: int = 0
    ai_observations: str | None = None

    @property
    def total_interactions(self) -> int:
        return (self.reactions_count or 0) + (self.comments_count or 0) + (self.shares_count or 0)


@dataclass(slots=True)
class MetricAlert:
    id: int | None
    page_id: int | None
    code: str
    alert_type: AlertSeverity
    title: str
    message: str
    metric: str
    created_at: datetime = field(default_factory=utc_now)


@dataclass(slots=True)
class AIReport:
    """Strategic AI report generated for a page (never stores BYOK API keys)."""

    id: int | None
    page_id: int
    user_id: int
    provider: AIProviderType
    executive_summary: str
    key_findings: list[str]
    recommendations: list[str]
    created_at: datetime = field(default_factory=utc_now)
