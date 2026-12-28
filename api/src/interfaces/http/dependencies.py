from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request, status

from src.application.dto import AIConfigDTO
from src.domain.entities import User
from src.domain.value_objects import AIProviderType
from src.infrastructure.security import InvalidTokenError
from src.interfaces.container import Container


def get_container(request: Request) -> Container:
    return request.app.state.container


ContainerDep = Annotated[Container, Depends(get_container)]


def get_current_user(
    container: ContainerDep,
    authorization: Annotated[str | None, Header()] = None,
) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
        )
    token = authorization.split(" ", 1)[1].strip()
    try:
        payload = container.jwt_service.decode_token(token)
    except InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    with container.uow() as uow:
        user = uow.users.get_by_id(payload.user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authenticated user not found",
            )
        return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]


def get_ai_config(
    container: ContainerDep,
    x_ai_provider: Annotated[str | None, Header(alias="X-AI-Provider")] = None,
    x_ai_api_key: Annotated[str | None, Header(alias="X-AI-Api-Key")] = None,
) -> AIConfigDTO:
    if x_ai_provider:
        try:
            provider = AIProviderType(x_ai_provider.strip().lower())
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported AI provider: {x_ai_provider}",
            ) from exc
    else:
        provider = container.settings.ai_provider

    api_key = x_ai_api_key.strip() if x_ai_api_key else None
    return AIConfigDTO(provider=provider, api_key=api_key)


AIConfigDep = Annotated[AIConfigDTO, Depends(get_ai_config)]
