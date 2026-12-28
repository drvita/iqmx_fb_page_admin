import json
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from src.domain.value_objects import AIProviderType, MetricRules

DEFAULT_DEV_JWT_SECRET = "change-me-in-production-pulseboard-secret-key"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "PulseBoard AI API"
    app_env: str = "development"
    social_provider: str = "demo"
    ai_provider: AIProviderType = AIProviderType.MOCK
    database_type: str = "sqlite"
    database_url: str = "sqlite:///./pulseboard.sqlite"
    cors_origins: str = "http://localhost:3000"

    jwt_secret: str = DEFAULT_DEV_JWT_SECRET
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440

    fb_app_id: str = ""
    fb_app_secret: str = ""
    fb_api_version: str = "v25.0"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    metric_rules_path: str = "config/metric_rules.json"

    @property
    def cors_origin_list(self) -> list[str]:
        origins = [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip() and origin.strip() != "*"
        ]
        return origins if origins else ["http://localhost:3000"]

    def validate_security_settings(self) -> None:
        if self.app_env.lower() == "production" and (
            not self.jwt_secret
            or self.jwt_secret == DEFAULT_DEV_JWT_SECRET
            or len(self.jwt_secret) < 32
        ):
            raise ValueError(
                "JWT_SECRET must be set to a secure secret (>= 32 chars) in production."
            )

    def load_metric_rules(self) -> MetricRules:
        path = Path(self.metric_rules_path)
        if not path.is_absolute():
            path = Path(__file__).resolve().parents[3] / self.metric_rules_path
        if not path.exists():
            return MetricRules()
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            defaults = MetricRules()
            return MetricRules(
                min_posts_28_days=int(raw.get("min_posts_28_days", defaults.min_posts_28_days)),
                min_post_age_days=float(raw.get("min_post_age_days", defaults.min_post_age_days)),
                min_post_engagement_rate=float(
                    raw.get("min_post_engagement_rate", defaults.min_post_engagement_rate)
                ),
                max_allowed_followers_decline_pct=float(
                    raw.get(
                        "max_allowed_followers_decline_pct",
                        defaults.max_allowed_followers_decline_pct,
                    )
                ),
                max_allowed_engagement_decline_pct=float(
                    raw.get(
                        "max_allowed_engagement_decline_pct",
                        defaults.max_allowed_engagement_decline_pct,
                    )
                ),
            )
        except Exception:
            return MetricRules()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
