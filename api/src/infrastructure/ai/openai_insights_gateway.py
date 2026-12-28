import httpx

from src.application.dto import MissingAPIKeyError
from src.domain.ports import AIInsightsContext, AIInsightsResult
from src.domain.value_objects import AIProviderType
from src.infrastructure.ai.gemini_insights_gateway import (
    build_insights_prompt,
    parse_ai_json_response,
)


class OpenAIAIInsightsGateway:
    """OpenAI Chat Completions adapter supporting environment key or per-request BYOK."""

    def __init__(
        self,
        *,
        default_api_key: str = "",
        model: str = "gpt-4o-mini",
        client: httpx.Client | None = None,
    ) -> None:
        self._default_api_key = default_api_key
        self._model = model
        self._external_client = client

    def generate_insights(
        self,
        context: AIInsightsContext,
        *,
        api_key: str | None = None,
    ) -> AIInsightsResult:
        resolved_key = (api_key or self._default_api_key).strip()
        if not resolved_key:
            raise MissingAPIKeyError(
                "Se requiere una API Key de OpenAI (BYOK o variable OPENAI_API_KEY)."
            )

        url = "https://api.openai.com/v1/chat/completions"
        payload = {
            "model": self._model,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "user", "content": build_insights_prompt(context)}],
        }
        headers = {"Authorization": f"Bearer {resolved_key}"}

        if self._external_client is not None:
            response = self._external_client.post(url, json=payload, headers=headers, timeout=30.0)
        else:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(url, json=payload, headers=headers)

        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return parse_ai_json_response(content, AIProviderType.OPENAI)
