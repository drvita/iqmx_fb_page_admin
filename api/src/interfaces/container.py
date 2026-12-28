from dataclasses import dataclass

from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

from src.domain.ports import AIInsightsGateway, SocialPlatformGateway
from src.domain.services import MetricEvaluator
from src.domain.value_objects import AIProviderType
from src.infrastructure.ai import build_ai_gateways
from src.infrastructure.persistence import (
    SQLAlchemyUnitOfWork,
    build_engine,
    build_session_factory,
)
from src.infrastructure.security import JWTService, PasswordHasher
from src.infrastructure.social import DemoSocialGateway, MetaGraphGateway
from src.interfaces.config import Settings, get_settings


@dataclass
class Container:
    """Composition root wiring infrastructure, security and domain services."""

    settings: Settings
    engine: Engine
    session_factory: sessionmaker[Session]
    jwt_service: JWTService
    password_hasher: PasswordHasher
    evaluator: MetricEvaluator
    social_gateway: SocialPlatformGateway
    ai_gateways: dict[AIProviderType, AIInsightsGateway]

    def uow(self) -> SQLAlchemyUnitOfWork:
        return SQLAlchemyUnitOfWork(self.session_factory)


def _build_social_gateway(settings: Settings) -> SocialPlatformGateway:
    if settings.social_provider.lower() == "meta":
        return MetaGraphGateway(
            app_id=settings.fb_app_id,
            app_secret=settings.fb_app_secret,
            api_version=settings.fb_api_version,
        )
    return DemoSocialGateway()


def build_container(settings: Settings | None = None) -> Container:
    resolved_settings = settings or get_settings()
    resolved_settings.validate_security_settings()
    engine = build_engine(resolved_settings.database_url, resolved_settings.database_type)
    session_factory = build_session_factory(engine)
    jwt_service = JWTService(
        secret=resolved_settings.jwt_secret,
        algorithm=resolved_settings.jwt_algorithm,
        expire_minutes=resolved_settings.jwt_expire_minutes,
    )
    evaluator = MetricEvaluator(resolved_settings.load_metric_rules())
    ai_gateways = build_ai_gateways(
        gemini_api_key=resolved_settings.gemini_api_key,
        gemini_model=resolved_settings.gemini_model,
        openai_api_key=resolved_settings.openai_api_key,
        openai_model=resolved_settings.openai_model,
    )
    return Container(
        settings=resolved_settings,
        engine=engine,
        session_factory=session_factory,
        jwt_service=jwt_service,
        password_hasher=PasswordHasher(),
        evaluator=evaluator,
        social_gateway=_build_social_gateway(resolved_settings),
        ai_gateways=ai_gateways,
    )
