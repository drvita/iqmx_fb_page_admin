from fastapi import APIRouter, HTTPException, status

from src.domain.entities import User
from src.interfaces.http.dependencies import ContainerDep, CurrentUserDep
from src.interfaces.http.schemas import (
    AuthTokenResponse,
    FacebookLoginRequest,
    UserResponse,
)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


def _to_user_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id or 0,
        name=user.name,
        email=user.email,
        provider=user.provider,
        is_demo=user.is_demo,
    )


def _require_user_id(user: User) -> int:
    if user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User record is missing an identifier",
        )
    return user.id


@router.post("/demo", response_model=AuthTokenResponse)
def login_demo(container: ContainerDep) -> AuthTokenResponse:
    """One-click demo login (only enabled when SOCIAL_PROVIDER=demo)."""
    if container.settings.social_provider.lower() != "demo":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demo mode is disabled when SOCIAL_PROVIDER is not 'demo'.",
        )

    with container.uow() as uow:
        user = uow.users.get_by_external_id("demo", "demo-evaluator-001")
        if user is None:
            user = uow.users.save(
                User(
                    id=None,
                    external_id="demo-evaluator-001",
                    provider="demo",
                    name="Evaluador Demo",
                    email="demo@pulseboard.ai",
                    is_demo=True,
                )
            )
            uow.commit()
        user_id = _require_user_id(user)

    token = container.jwt_service.create_access_token(
        user_id=user_id,
        provider=user.provider,
        is_demo=True,
    )
    return AuthTokenResponse(access_token=token, user=_to_user_response(user))


@router.post("/facebook", response_model=AuthTokenResponse)
def login_facebook(
    payload: FacebookLoginRequest,
    container: ContainerDep,
) -> AuthTokenResponse:
    """Validate a Facebook SDK access token and issue a PulseBoard JWT."""
    profile = container.social_gateway.verify_user_token(payload.access_token)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Facebook access token",
        )

    container.social_gateway.exchange_long_lived_token(payload.access_token)

    with container.uow() as uow:
        user = uow.users.get_by_external_id("facebook", profile.external_id)
        if user is None:
            user = uow.users.save(
                User(
                    id=None,
                    external_id=profile.external_id,
                    provider="facebook",
                    name=profile.name,
                    email=profile.email,
                    is_demo=False,
                )
            )
        else:
            user.name = profile.name
            user.email = profile.email or user.email
            user = uow.users.save(user)
        uow.commit()
        user_id = _require_user_id(user)

    token = container.jwt_service.create_access_token(
        user_id=user_id,
        provider=user.provider,
        is_demo=False,
    )
    return AuthTokenResponse(access_token=token, user=_to_user_response(user))


@router.get("/me", response_model=UserResponse)
def get_me(current_user: CurrentUserDep) -> UserResponse:
    return _to_user_response(current_user)
