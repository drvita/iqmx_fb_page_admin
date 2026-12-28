from enum import StrEnum


class SocialPlatform(StrEnum):
    """Supported social media platforms (extensible to Instagram/LinkedIn)."""

    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"


class AIProviderType(StrEnum):
    """Supported AI insight providers."""

    MOCK = "mock"
    GEMINI = "gemini"
    OPENAI = "openai"


class AlertSeverity(StrEnum):
    """Severity levels for evaluated metric alerts."""

    WARNING = "warning"
    DANGER = "danger"
    INFO = "info"


class PostRatingStatus(StrEnum):
    """Performance status for an individual post."""

    EXCELLENT = "excellent"
    MODERATE = "moderate"
    POOR = "poor"
    RECENT = "recent"
