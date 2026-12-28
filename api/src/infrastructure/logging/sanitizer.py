import logging
import re
from collections.abc import Mapping

REDACTED = "[REDACTED]"

SENSITIVE_HEADER_NAMES = frozenset(
    {
        "authorization",
        "x-ai-api-key",
        "x-goog-api-key",
        "cookie",
        "set-cookie",
    }
)

_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(r"(?i)((?:bearer|basic)\s+)[A-Za-z0-9._\-+/=]+"),
        rf"\1{REDACTED}",
    ),
    (
        re.compile(
            r"(?i)(x-ai-api-key|x-goog-api-key|authorization|fb_app_secret|access_token)"
            r"([\"']?\s*[:=]\s*[\"']?)([^\s,\"';&}]+)"
        ),
        rf"\1\2{REDACTED}",
    ),
    (
        re.compile(r"\bsk-[A-Za-z0-9_\-]{12,}\b"),
        REDACTED,
    ),
    (
        re.compile(r"\bAIza[A-Za-z0-9_\-]{12,}\b"),
        REDACTED,
    ),
)


def sanitize_text(value: str) -> str:
    """Mask tokens, API keys, and secrets from a log message."""
    sanitized = value
    for pattern, replacement in _PATTERNS:
        sanitized = pattern.sub(replacement, sanitized)
    return sanitized


def sanitize_headers(headers: Mapping[str, str]) -> dict[str, str]:
    """Return a copy of headers with sensitive values redacted."""
    return {
        key: (REDACTED if key.lower() in SENSITIVE_HEADER_NAMES else value)
        for key, value in headers.items()
    }


class SanitizingLogFilter(logging.Filter):
    """Logging filter that redacts credentials and BYOK keys from log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = sanitize_text(record.getMessage())
        record.args = ()
        if record.exc_text:
            record.exc_text = sanitize_text(record.exc_text)
        return True


def install_sanitizing_log_filter() -> SanitizingLogFilter:
    """Attach SanitizingLogFilter to all active handlers so child logs are redacted."""
    log_filter = SanitizingLogFilter()
    logger_names = ("", "uvicorn", "uvicorn.access", "uvicorn.error", "httpx")
    for name in logger_names:
        logger = logging.getLogger(name)
        for handler in logger.handlers:
            if not any(isinstance(f, SanitizingLogFilter) for f in handler.filters):
                handler.addFilter(log_filter)
    return log_filter
