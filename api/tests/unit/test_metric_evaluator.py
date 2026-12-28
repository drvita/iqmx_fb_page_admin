from datetime import UTC, datetime, timedelta

from src.domain.entities import SocialPage, SocialPost
from src.domain.services import MetricEvaluator
from src.domain.value_objects import (
    AlertSeverity,
    MetricRules,
    PostRatingStatus,
    SocialPlatform,
)


def _make_page(
    *,
    followers: int = 1000,
    followers_change: float = 0.0,
    engagement_change: float = 0.0,
) -> SocialPage:
    return SocialPage(
        id=1,
        user_id=1,
        platform=SocialPlatform.FACEBOOK,
        external_page_id="fb-page-1",
        name="Pulse Coffee",
        followers=followers,
        followers_change=followers_change,
        engagement_change=engagement_change,
    )


def _make_post(
    external_post_id: str,
    *,
    age_days: float,
    reactions: int = 0,
    comments: int = 0,
    shares: int = 0,
    message: str = "Post de prueba",
    now: datetime,
) -> SocialPost:
    return SocialPost(
        id=None,
        page_id=1,
        external_post_id=external_post_id,
        message=message,
        created_time=now - timedelta(days=age_days),
        reactions_count=reactions,
        comments_count=comments,
        shares_count=shares,
    )


def test_evaluate_page_flags_low_frequency_and_declines() -> None:
    now = datetime(2026, 12, 28, 12, 0, tzinfo=UTC)
    evaluator = MetricEvaluator(
        MetricRules(
            min_posts_28_days=4,
            min_post_age_days=2.0,
            min_post_engagement_rate=0.01,
            max_allowed_followers_decline_pct=-2.0,
            max_allowed_engagement_decline_pct=-10.0,
        )
    )
    page = _make_page(followers=1000, followers_change=-3.5, engagement_change=-15.0)
    posts = [
        _make_post("p1", age_days=5, reactions=2, comments=1, shares=0, now=now),
    ]

    alerts = evaluator.evaluate_page(page, posts, now=now)
    codes = {a.code for a in alerts}
    assert "low_posting_frequency" in codes
    assert "followers_decline" in codes
    assert "engagement_decline" in codes
    assert "low_engagement_post_p1" in codes

    severities = {a.code: a.alert_type for a in alerts}
    assert severities["low_posting_frequency"] == AlertSeverity.WARNING
    assert severities["followers_decline"] == AlertSeverity.DANGER
    assert severities["engagement_decline"] == AlertSeverity.DANGER
    assert severities["low_engagement_post_p1"] == AlertSeverity.INFO


def test_evaluate_page_no_alerts_when_healthy() -> None:
    now = datetime(2026, 12, 28, 12, 0, tzinfo=UTC)
    evaluator = MetricEvaluator(MetricRules(min_posts_28_days=2))
    page = _make_page(followers=500, followers_change=2.0, engagement_change=5.0)
    posts = [
        _make_post("p1", age_days=4, reactions=10, comments=2, shares=1, now=now),
        _make_post("p2", age_days=1, reactions=0, comments=0, shares=0, now=now),
    ]

    alerts = evaluator.evaluate_page(page, posts, now=now)
    assert alerts == []


def test_calculate_post_rating_levels() -> None:
    now = datetime(2026, 12, 28, 12, 0, tzinfo=UTC)
    evaluator = MetricEvaluator(MetricRules(min_post_age_days=2.0, min_post_engagement_rate=0.01))

    recent = _make_post("r", age_days=0.5, reactions=0, now=now)
    excellent = _make_post("e", age_days=5, reactions=10, comments=2, now=now)
    moderate = _make_post("m", age_days=5, reactions=5, now=now)
    poor = _make_post("p", age_days=5, reactions=1, now=now)

    assert evaluator.calculate_post_rating(recent, 1000, now=now).status == PostRatingStatus.RECENT
    assert (
        evaluator.calculate_post_rating(excellent, 1000, now=now).status
        == PostRatingStatus.EXCELLENT
    )
    assert (
        evaluator.calculate_post_rating(moderate, 1000, now=now).status == PostRatingStatus.MODERATE
    )
    assert evaluator.calculate_post_rating(poor, 1000, now=now).status == PostRatingStatus.POOR
