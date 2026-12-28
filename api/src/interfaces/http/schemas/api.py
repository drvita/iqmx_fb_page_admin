from datetime import datetime

from pydantic import BaseModel, Field

from src.domain.value_objects import (
    AIProviderType,
    AlertSeverity,
    PostRatingStatus,
    SocialPlatform,
)


class UserResponse(BaseModel):
    id: int
    name: str
    email: str | None = None
    provider: str
    is_demo: bool


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class FacebookLoginRequest(BaseModel):
    access_token: str = Field(min_length=1)


class SyncPagesRequest(BaseModel):
    access_token: str | None = None
    days: int = Field(default=28, ge=1, le=90)


class PageSummaryResponse(BaseModel):
    id: int
    platform: SocialPlatform
    external_page_id: str
    name: str
    category: str | None = None
    followers: int
    followers_change: float
    reach: int
    reach_change: float
    engagement: int
    engagement_change: float
    new_posts_count: int
    new_posts_change: int
    last_sync_at: datetime | None = None


class SyncPagesResponse(BaseModel):
    synced_pages: int
    synced_posts: int
    alerts_generated: int
    pages: list[PageSummaryResponse]


class AlertResponse(BaseModel):
    id: int | None = None
    code: str
    type: AlertSeverity
    title: str
    message: str
    metric: str


class PostResponse(BaseModel):
    id: int
    external_post_id: str
    message: str | None = None
    created_time: datetime | None = None
    is_published: bool
    full_picture: str | None = None
    reactions_count: int
    comments_count: int
    shares_count: int
    total_interactions: int
    rating_label: str
    rating_status: PostRatingStatus
    ai_observations: str | None = None


class DashboardResponse(BaseModel):
    page: PageSummaryResponse
    alerts: list[AlertResponse]
    posts: list[PostResponse]


class AIReportResponse(BaseModel):
    id: int
    page_id: int
    provider: AIProviderType
    executive_summary: str
    key_findings: list[str]
    recommendations: list[str]
    created_at: datetime
