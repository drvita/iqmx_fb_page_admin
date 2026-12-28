from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import jwt


@dataclass(frozen=True, slots=True)
class TokenPayload:
    user_id: int
    provider: str
    is_demo: bool


class InvalidTokenError(Exception):
    """Raised when a JWT cannot be decoded or is invalid/expired."""


class JWTService:
    """Issue and verify signed JWT access tokens."""

    def __init__(
        self,
        *,
        secret: str,
        algorithm: str = "HS256",
        expire_minutes: int = 1440,
    ) -> None:
        self._secret = secret
        self._algorithm = algorithm
        self._expire_minutes = expire_minutes

    def create_access_token(
        self,
        *,
        user_id: int,
        provider: str,
        is_demo: bool = False,
    ) -> str:
        now = datetime.now(UTC)
        payload = {
            "sub": str(user_id),
            "provider": provider,
            "is_demo": is_demo,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=self._expire_minutes)).timestamp()),
        }
        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def decode_token(self, token: str) -> TokenPayload:
        try:
            payload = jwt.decode(token, self._secret, algorithms=[self._algorithm])
            return TokenPayload(
                user_id=int(payload["sub"]),
                provider=str(payload.get("provider", "demo")),
                is_demo=bool(payload.get("is_demo", False)),
            )
        except (jwt.PyJWTError, KeyError, ValueError, TypeError) as exc:
            raise InvalidTokenError("Token inválido o expirado") from exc
