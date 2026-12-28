from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.domain.entities import User
from src.domain.value_objects import AIProviderType
from src.infrastructure.logging import REDACTED, sanitize_headers, sanitize_text
from src.infrastructure.persistence import Base
from src.infrastructure.security import PasswordHasher
from src.interfaces.config import DEFAULT_DEV_JWT_SECRET, Settings
from src.interfaces.main import create_app


def _make_app(tmp_path: Path, *, social_provider: str = "demo", cors_origins: str = "http://localhost:3000"):
    settings = Settings(
        app_env="development",
        social_provider=social_provider,
        ai_provider=AIProviderType.MOCK,
        database_type="sqlite",
        database_url=f"sqlite:///{tmp_path / 'api_v1.sqlite'}",
        cors_origins=cors_origins,
        jwt_secret="test-secret-key-for-integration-suite",
    )
    app = create_app(settings)
    Base.metadata.create_all(app.state.container.engine)
    return app


def test_full_demo_flow_and_byok_safety(tmp_path: Path) -> None:
    app = _make_app(tmp_path)
    with TestClient(app) as client:
        # 1. Demo login
        auth_resp = client.post("/api/v1/auth/demo")
        assert auth_resp.status_code == 200
        token = auth_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 2. Me
        me_resp = client.get("/api/v1/auth/me", headers=headers)
        assert me_resp.status_code == 200
        assert me_resp.json()["is_demo"] is True

        # 3. Sync pages
        sync_resp = client.post("/api/v1/pages/sync", headers=headers)
        assert sync_resp.status_code == 200
        assert sync_resp.json()["synced_pages"] == 2
        page_id = sync_resp.json()["pages"][0]["id"]

        # 4. List pages
        pages_resp = client.get("/api/v1/pages", headers=headers)
        assert pages_resp.status_code == 200
        assert len(pages_resp.json()) == 2

        # 5. Dashboard
        dash_resp = client.get(f"/api/v1/pages/{page_id}/dashboard", headers=headers)
        assert dash_resp.status_code == 200
        dash = dash_resp.json()
        assert dash["page"]["name"] == "Pulse Coffee Roasters"
        assert len(dash["posts"]) == 5

        # 6. Generate Mock AI Report (passing dummy BYOK header must not leak)
        report_resp = client.post(
            f"/api/v1/reports/{page_id}",
            headers={
                **headers,
                "X-AI-Provider": "mock",
                "X-AI-Api-Key": "sk-super-secret-never-persist",
            },
        )
        assert report_resp.status_code == 200
        report = report_resp.json()
        assert report["provider"] == "mock"
        assert len(report["recommendations"]) == 3
        assert "sk-super-secret-never-persist" not in str(report)

        # 7. List reports
        list_resp = client.get(f"/api/v1/reports/{page_id}", headers=headers)
        assert list_resp.status_code == 200
        assert len(list_resp.json()) == 1

        # 8. Gemini without API key returns 400
        missing_key_resp = client.post(
            f"/api/v1/reports/{page_id}",
            headers={**headers, "X-AI-Provider": "gemini"},
        )
        assert missing_key_resp.status_code == 400


def test_user_isolation_and_auth_enforcement(tmp_path: Path) -> None:
    app = _make_app(tmp_path)
    with TestClient(app) as client:
        # Unauthenticated requests rejected
        assert client.get("/api/v1/pages").status_code == 401

        # User A logs in & syncs
        token_a = client.post("/api/v1/auth/demo").json()["access_token"]
        sync_a = client.post(
            "/api/v1/pages/sync",
            headers={"Authorization": f"Bearer {token_a}"},
        )
        page_id_a = sync_a.json()["pages"][0]["id"]

        # Create User B directly via UoW and mint JWT
        container = app.state.container
        with container.uow() as uow:
            user_b = uow.users.save(
                User(
                    id=None,
                    external_id="other-user",
                    provider="demo",
                    name="Other User",
                    is_demo=True,
                )
            )
            uow.commit()
            assert user_b.id is not None
        token_b = container.jwt_service.create_access_token(
            user_id=user_b.id,
            provider="demo",
            is_demo=True,
        )
        headers_b = {"Authorization": f"Bearer {token_b}"}

        # User B cannot read or generate reports for User A's page
        dash_b = client.get(f"/api/v1/pages/{page_id_a}/dashboard", headers=headers_b)
        assert dash_b.status_code == 403
        assert client.post(f"/api/v1/reports/{page_id_a}", headers=headers_b).status_code == 403
        assert client.get(f"/api/v1/reports/{page_id_a}", headers=headers_b).status_code == 403


def test_demo_disabled_when_social_provider_is_meta(tmp_path: Path) -> None:
    app = _make_app(tmp_path, social_provider="meta")
    with TestClient(app) as client:
        resp = client.post("/api/v1/auth/demo")
        assert resp.status_code == 403


def test_strict_cors_excludes_wildcard(tmp_path: Path) -> None:
    settings = Settings(cors_origins="*, http://localhost:3000, https://pulseboard.example")
    assert "*" not in settings.cors_origin_list
    assert settings.cors_origin_list == ["http://localhost:3000", "https://pulseboard.example"]

    app = _make_app(tmp_path, cors_origins="http://localhost:3000")
    with TestClient(app) as client:
        ok = client.options(
            "/api/v1/auth/demo",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert ok.headers.get("access-control-allow-origin") == "http://localhost:3000"

        blocked = client.options(
            "/api/v1/auth/demo",
            headers={
                "Origin": "https://evil.example",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert blocked.headers.get("access-control-allow-origin") is None


def test_production_rejects_default_and_short_jwt_secret() -> None:
    with pytest.raises(ValueError):
        Settings(
            app_env="production",
            jwt_secret=DEFAULT_DEV_JWT_SECRET,
        ).validate_security_settings()
    with pytest.raises(ValueError):
        Settings(app_env="production", jwt_secret="too-short-secret").validate_security_settings()


def test_missing_page_and_invalid_jwt_and_facebook_auth(tmp_path: Path) -> None:
    app = _make_app(tmp_path)
    with TestClient(app) as client:
        # Invalid JWT returns 401
        bad_jwt = client.get("/api/v1/pages", headers={"Authorization": "Bearer invalid.jwt.token"})
        assert bad_jwt.status_code == 401

        # Facebook login with valid demo token
        fb_ok = client.post("/api/v1/auth/facebook", json={"access_token": "valid-fb-tok"})
        assert fb_ok.status_code == 200
        assert fb_ok.json()["user"]["provider"] == "facebook"
        token = fb_ok.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Non-existent page returns 404
        assert client.get("/api/v1/pages/99999/dashboard", headers=headers).status_code == 404
        assert client.post("/api/v1/reports/99999", headers=headers).status_code == 404


def test_log_sanitizer_and_password_hasher() -> None:
    import logging

    raw = (
        "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.abc.def "
        "Authorization: Basic dXNlcjpwYXNz "
        "X-AI-Api-Key=sk-1234567890abcdef x-goog-api-key=AIzaSyA1234567890abcdef "
        "access_token=fb_tok_98765 FB_APP_SECRET=mysecret123"
    )
    sanitized = sanitize_text(raw)
    assert "eyJhbGciOiJIUzI1NiJ9" not in sanitized
    assert "dXNlcjpwYXNz" not in sanitized
    assert "sk-1234567890abcdef" not in sanitized
    assert "mysecret123" not in sanitized
    assert "AIzaSyA1234567890abcdef" not in sanitized
    assert "fb_tok_98765" not in sanitized
    assert REDACTED in sanitized

    # Child logger propagating to handler with SanitizingLogFilter
    from src.infrastructure.logging import SanitizingLogFilter

    captured: list[str] = []

    class _ListHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            captured.append(self.format(record))

    handler = _ListHandler()
    handler.addFilter(SanitizingLogFilter())
    root = logging.getLogger()
    root.addHandler(handler)
    try:
        child = logging.getLogger("pulseboard.test.child")
        child.warning("Leak X-AI-Api-Key=sk-childsecret12345678")
    finally:
        root.removeHandler(handler)
    assert any(REDACTED in msg and "sk-childsecret12345678" not in msg for msg in captured)

    headers = sanitize_headers(
        {
            "Authorization": "Bearer abc",
            "X-AI-Api-Key": "secret",
            "Content-Type": "application/json",
        }
    )
    assert headers["Authorization"] == REDACTED
    assert headers["X-AI-Api-Key"] == REDACTED
    assert headers["Content-Type"] == "application/json"

    hasher = PasswordHasher()
    hashed = hasher.hash_password("PulseBoard!2026")
    assert hasher.verify_password("PulseBoard!2026", hashed) is True
    assert hasher.verify_password("wrong", hashed) is False
