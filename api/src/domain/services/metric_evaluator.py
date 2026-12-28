from datetime import UTC, datetime

from src.domain.entities import MetricAlert, SocialPage, SocialPost, utc_now
from src.domain.value_objects import AlertSeverity, MetricRules, PostRating, PostRatingStatus


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


class MetricEvaluator:
    """Pure domain service that evaluates page metrics and post engagement."""

    def __init__(self, rules: MetricRules | None = None) -> None:
        self.rules = rules or MetricRules()

    def evaluate_page(
        self,
        page: SocialPage,
        recent_posts: list[SocialPost],
        *,
        now: datetime | None = None,
    ) -> list[MetricAlert]:
        """Evaluate page KPIs and recent posts against configured rules."""
        reference_time = _ensure_utc(now) if now is not None else utc_now()
        alerts: list[MetricAlert] = []

        # 1. Posting frequency rule (last 28 days)
        posts_count = len(recent_posts)
        if posts_count < self.rules.min_posts_28_days:
            alerts.append(
                MetricAlert(
                    id=None,
                    page_id=page.id,
                    code="low_posting_frequency",
                    alert_type=AlertSeverity.WARNING,
                    title="Baja frecuencia de publicación",
                    message=(
                        f"Solo has publicado {posts_count} veces en los últimos 28 días. "
                        f"Se sugiere un mínimo de {self.rules.min_posts_28_days} publicaciones "
                        "para mantener activo tu alcance."
                    ),
                    metric="posts",
                    created_at=reference_time,
                )
            )

        # 2. Followers decline rule
        followers_change = page.followers_change or 0.0
        if followers_change < self.rules.max_allowed_followers_decline_pct:
            alerts.append(
                MetricAlert(
                    id=None,
                    page_id=page.id,
                    code="followers_decline",
                    alert_type=AlertSeverity.DANGER,
                    title="Pérdida de seguidores",
                    message=(
                        f"Tu total de seguidores ha decrecido un {followers_change}% "
                        "en este periodo. Considera ajustar la relevancia de tus publicaciones."
                    ),
                    metric="followers",
                    created_at=reference_time,
                )
            )

        # 3. Engagement decline rule
        engagement_change = page.engagement_change or 0.0
        if engagement_change < self.rules.max_allowed_engagement_decline_pct:
            alerts.append(
                MetricAlert(
                    id=None,
                    page_id=page.id,
                    code="engagement_decline",
                    alert_type=AlertSeverity.DANGER,
                    title="Caída en interacciones",
                    message=(
                        f"Las interacciones generales de la página han caído un "
                        f"{engagement_change}% en comparación con el periodo anterior. "
                        "Revisa el contenido de las publicaciones más recientes."
                    ),
                    metric="engagement",
                    created_at=reference_time,
                )
            )

        # 4. Individual post engagement rate (only meaningful with >= 10 followers)
        followers = page.followers or 0
        if followers >= 10:
            for post in recent_posts:
                if post.created_time is None:
                    continue
                age_days = (reference_time - _ensure_utc(post.created_time)).total_seconds() / 86400
                if age_days < self.rules.min_post_age_days:
                    continue
                interactions = post.total_interactions
                rate = interactions / followers
                if rate < self.rules.min_post_engagement_rate:
                    message_text = post.message or "Publicación sin texto"
                    preview = (
                        f"{message_text[:35]}..."
                        if len(message_text) > 35
                        else message_text
                    )
                    age_str = f"{int(age_days)}" if age_days >= 1 else f"{age_days:.1f}"
                    alerts.append(
                        MetricAlert(
                            id=None,
                            page_id=page.id,
                            code=f"low_engagement_post_{post.external_post_id}",
                            alert_type=AlertSeverity.INFO,
                            title="Baja interacción en publicación",
                            message=(
                                f"La publicación '{preview}' (hace {age_str} días) tiene baja "
                                f"interacción: tasa del {rate:.2%} ({interactions} interacciones) "
                                f"vs. objetivo esperado {self.rules.min_post_engagement_rate:.1%}."
                            ),
                            metric="posts",
                            created_at=reference_time,
                        )
                    )

        return alerts

    def calculate_post_rating(
        self,
        post: SocialPost,
        followers_count: int,
        *,
        now: datetime | None = None,
    ) -> PostRating:
        """Compute performance rating for an individual post."""
        if post.created_time is None:
            return PostRating(label="Reciente", status=PostRatingStatus.RECENT)

        reference_time = _ensure_utc(now) if now is not None else utc_now()
        age_days = (reference_time - _ensure_utc(post.created_time)).total_seconds() / 86400
        interactions = post.total_interactions

        if age_days < self.rules.min_post_age_days:
            return PostRating(label="Reciente", status=PostRatingStatus.RECENT)

        if followers_count < 10:
            if interactions >= 1:
                return PostRating(label="Excelente", status=PostRatingStatus.EXCELLENT)
            return PostRating(label="Regular", status=PostRatingStatus.MODERATE)

        rate = interactions / followers_count
        if rate >= self.rules.min_post_engagement_rate:
            return PostRating(label="Excelente", status=PostRatingStatus.EXCELLENT)
        if rate >= self.rules.min_post_engagement_rate * 0.5:
            return PostRating(label="Regular", status=PostRatingStatus.MODERATE)
        return PostRating(label="Baja", status=PostRatingStatus.POOR)
