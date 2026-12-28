import json

import httpx

from src.application.dto import MissingAPIKeyError
from src.domain.ports import AIInsightsContext, AIInsightsResult
from src.domain.value_objects import AIProviderType


def build_insights_prompt(context: AIInsightsContext) -> str:
    """Build a structured analytics prompt without any sensitive credentials."""
    alerts_text = "\n".join(
        f"- [{a.alert_type.value}] {a.title}: {a.message}" for a in context.alerts
    )
    posts_text = "\n".join(
        f"- ({p.total_interactions} int.) {(p.message or 'Sin texto')[:100]}"
        for p in context.posts[:10]
    )
    return (
        "Eres un analista senior de redes sociales. Responde SOLO con JSON válido con claves: "
        '"executive_summary" (string), "key_findings" (lista de 2-4 strings), '
        '"recommendations" (lista de exactamente 3 strings accionables).\n\n'
        f"Página: {context.page_name} ({context.platform.value})\n"
        f"Seguidores: {context.followers} (cambio {context.followers_change}%)\n"
        f"Alcance 28d: {context.reach} (cambio {context.reach_change}%)\n"
        f"Interacciones 28d: {context.engagement} (cambio {context.engagement_change}%)\n"
        f"Posts 28d: {context.new_posts_count}\n"
        f"Alertas:\n{alerts_text or '- Sin alertas'}\n"
        f"Posts recientes:\n{posts_text or '- Sin posts'}"
    )


def parse_ai_json_response(raw_text: str, provider: AIProviderType) -> AIInsightsResult:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = [line for line in cleaned.splitlines() if not line.startswith("```")]
        cleaned = "\n".join(lines).strip()
    data = json.loads(cleaned)
    findings = [str(item) for item in data.get("key_findings", [])][:5]
    recommendations = [str(item) for item in data.get("recommendations", [])][:3]
    return AIInsightsResult(
        provider=provider,
        executive_summary=str(data.get("executive_summary", "")).strip(),
        key_findings=findings,
        recommendations=recommendations,
    )


class GeminiAIInsightsGateway:
    """Google Gemini API adapter supporting environment key or per-request BYOK."""

    def __init__(
        self,
        *,
        default_api_key: str = "",
        model: str = "gemini-2.0-flash",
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
                "Se requiere una API Key de Gemini (BYOK o variable GEMINI_API_KEY)."
            )

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self._model}:generateContent"
        )
        payload = {
            "contents": [{"parts": [{"text": build_insights_prompt(context)}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        }
        headers = {"x-goog-api-key": resolved_key}

        if self._external_client is not None:
            response = self._external_client.post(url, json=payload, headers=headers, timeout=30.0)
        else:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(url, json=payload, headers=headers)

        response.raise_for_status()
        candidates = response.json().get("candidates", [])
        text = candidates[0]["content"]["parts"][0]["text"]
        return parse_ai_json_response(text, AIProviderType.GEMINI)
