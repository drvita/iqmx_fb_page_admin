import json
from datetime import UTC, datetime

import httpx
import pytest

from src.application.dto import MissingAPIKeyError
from src.domain.entities import MetricAlert, SocialPost
from src.domain.ports import AIInsightsContext
from src.domain.value_objects import AIProviderType, AlertSeverity, SocialPlatform
from src.infrastructure.ai import (
    GeminiAIInsightsGateway,
    MockAIInsightsGateway,
    OpenAIAIInsightsGateway,
)


def _sample_context() -> AIInsightsContext:
    now = datetime(2026, 12, 28, 12, 0, tzinfo=UTC)
    return AIInsightsContext(
        page_name="Pulse Coffee Roasters",
        platform=SocialPlatform.FACEBOOK,
        followers=10000,
        followers_change=2.5,
        reach=45000,
        reach_change=8.1,
        engagement=3200,
        engagement_change=-4.2,
        new_posts_count=6,
        alerts=[
            MetricAlert(
                id=1,
                page_id=1,
                code="low_posting_frequency",
                alert_type=AlertSeverity.WARNING,
                title="Baja frecuencia",
                message="Publicar más seguido.",
                metric="posts",
                created_at=now,
            )
        ],
        posts=[
            SocialPost(
                id=1,
                page_id=1,
                external_post_id="p1",
                message="Guía V60",
                created_time=now,
                reactions_count=200,
                comments_count=40,
                shares_count=25,
            ),
            SocialPost(
                id=2,
                page_id=1,
                external_post_id="p2",
                message="Horario actualizado",
                created_time=now,
                reactions_count=12,
                comments_count=1,
                shares_count=0,
            ),
        ],
    )


def test_mock_ai_gateway_is_deterministic_offline() -> None:
    gateway = MockAIInsightsGateway()
    result = gateway.generate_insights(_sample_context(), api_key="ignored-key")
    assert result.provider == AIProviderType.MOCK
    assert "Pulse Coffee Roasters" in result.executive_summary
    assert len(result.key_findings) >= 2
    assert len(result.recommendations) == 3


def test_gemini_gateway_requires_key() -> None:
    gateway = GeminiAIInsightsGateway(default_api_key="")
    with pytest.raises(MissingAPIKeyError):
        gateway.generate_insights(_sample_context())


def test_gemini_gateway_uses_byok_header_without_persisting() -> None:
    captured_headers: dict[str, str] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured_headers.update(dict(request.headers))
        payload = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": json.dumps(
                                    {
                                        "executive_summary": "Resumen Gemini.",
                                        "key_findings": ["Hallazgo 1", "Hallazgo 2"],
                                        "recommendations": ["Rec 1", "Rec 2", "Rec 3"],
                                    }
                                )
                            }
                        ]
                    }
                }
            ]
        }
        return httpx.Response(200, json=payload)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    gateway = GeminiAIInsightsGateway(default_api_key="", client=client)
    result = gateway.generate_insights(_sample_context(), api_key="byok-gemini-test")
    assert captured_headers.get("x-goog-api-key") == "byok-gemini-test"
    assert result.provider == AIProviderType.GEMINI
    assert result.executive_summary == "Resumen Gemini."
    assert len(result.recommendations) == 3


def test_openai_gateway_requires_key() -> None:
    gateway = OpenAIAIInsightsGateway(default_api_key="")
    with pytest.raises(MissingAPIKeyError):
        gateway.generate_insights(_sample_context())


def test_openai_gateway_uses_byok_bearer() -> None:
    captured_auth = ""

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal captured_auth
        captured_auth = request.headers.get("authorization", "")
        payload = {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "executive_summary": "Resumen OpenAI.",
                                "key_findings": ["Hallazgo A", "Hallazgo B"],
                                "recommendations": ["Acción 1", "Acción 2", "Acción 3"],
                            }
                        )
                    }
                }
            ]
        }
        return httpx.Response(200, json=payload)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    gateway = OpenAIAIInsightsGateway(default_api_key="", client=client)
    result = gateway.generate_insights(_sample_context(), api_key="byok-openai-test")
    assert captured_auth == "Bearer byok-openai-test"
    assert result.provider == AIProviderType.OPENAI
    assert result.executive_summary == "Resumen OpenAI."
    assert len(result.recommendations) == 3
