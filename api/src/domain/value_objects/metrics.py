from dataclasses import dataclass

from src.domain.value_objects.enums import PostRatingStatus


@dataclass(frozen=True, slots=True)
class PostRating:
    """Calculated performance rating for a single social post."""

    label: str
    status: PostRatingStatus


@dataclass(frozen=True, slots=True)
class MetricRules:
    """Configurable thresholds for evaluating page and post performance."""

    min_posts_28_days: int = 4
    min_post_age_days: float = 2.0
    min_post_engagement_rate: float = 0.01
    max_allowed_followers_decline_pct: float = -2.0
    max_allowed_engagement_decline_pct: float = -10.0
