from src.domain.ports import AIInsightsGateway
from src.domain.value_objects import AIProviderType
from src.infrastructure.ai.gemini_insights_gateway import GeminiAIInsightsGateway
from src.infrastructure.ai.mock_insights_gateway import MockAIInsightsGateway
from src.infrastructure.ai.openai_insights_gateway import OpenAIAIInsightsGateway

__all__ = [
    "GeminiAIInsightsGateway",
    "MockAIInsightsGateway",
    "OpenAIAIInsightsGateway",
    "build_ai_gateways",
]


def build_ai_gateways(
    *,
    gemini_api_key: str = "",
    gemini_model: str = "gemini-2.0-flash",
    openai_api_key: str = "",
    openai_model: str = "gpt-4o-mini",
) -> dict[AIProviderType, AIInsightsGateway]:
    return {
        AIProviderType.MOCK: MockAIInsightsGateway(),
        AIProviderType.GEMINI: GeminiAIInsightsGateway(
            default_api_key=gemini_api_key,
            model=gemini_model,
        ),
        AIProviderType.OPENAI: OpenAIAIInsightsGateway(
            default_api_key=openai_api_key,
            model=openai_model,
        ),
    }
