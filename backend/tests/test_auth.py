from __future__ import annotations

from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi.testclient import TestClient

from app.auth import SESSION_COOKIE_NAME, session_store
from app.main import app


def _set_auth_env(monkeypatch: pytest.MonkeyPatch, *, ttl_minutes: int = 60) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://user:pass@127.0.0.1:5432/second_brain_test")
    monkeypatch.setenv("AUTH_OWNER_SUBJECT", "owner-123")
    monkeypatch.setenv("AUTH_ISSUER", "https://issuer.example.test/")
    monkeypatch.setenv("AUTH_AUDIENCE", "second-brain-api")
    monkeypatch.setenv("AUTH_TEST_JWT_SECRET", "test-secret")
    monkeypatch.setenv("SESSION_TTL_MINUTES", str(ttl_minutes))
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "false")


def _identity_token(
    *,
    subject: str = "owner-123",
    issuer: str = "https://issuer.example.test/",
    audience: str = "second-brain-api",
    expires_in_seconds: int = 600,
) -> str:
    now = datetime.now(UTC)
    return jwt.encode(
        {
            "sub": subject,
            "iss": issuer,
            "aud": audience,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(seconds=expires_in_seconds)).timestamp()),
        },
        "test-secret",
        algorithm="HS256",
    )


def test_unauthenticated_route_is_denied(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_auth_env(monkeypatch)
    client = TestClient(app)

    response = client.get("/api/v1/me")

    assert response.status_code == 401


def test_login_rejects_wrong_issuer_audience_and_identity(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_auth_env(monkeypatch)
    client = TestClient(app)

    wrong_issuer = client.post(
        "/api/v1/auth/login",
        json={"id_token": _identity_token(issuer="https://bad.example.test/")},
    )
    wrong_audience = client.post(
        "/api/v1/auth/login",
        json={"id_token": _identity_token(audience="wrong-audience")},
    )
    wrong_identity = client.post(
        "/api/v1/auth/login",
        json={"id_token": _identity_token(subject="other-user")},
    )

    assert wrong_issuer.status_code == 401
    assert wrong_audience.status_code == 401
    assert wrong_identity.status_code == 403


def test_csrf_required_for_authenticated_mutations(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_auth_env(monkeypatch)
    client = TestClient(app)
    login_response = client.post("/api/v1/auth/login", json={"id_token": _identity_token()})
    csrf_token = login_response.json()["csrf_token"]

    missing_csrf = client.post("/api/v1/protected/ping")
    invalid_csrf = client.post("/api/v1/protected/ping", headers={"X-CSRF-Token": "bad-token"})
    valid_csrf = client.post("/api/v1/protected/ping", headers={"X-CSRF-Token": csrf_token})

    assert missing_csrf.status_code == 403
    assert invalid_csrf.status_code == 403
    assert valid_csrf.status_code == 200


def test_logout_revokes_active_session(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_auth_env(monkeypatch)
    client = TestClient(app)
    login_response = client.post("/api/v1/auth/login", json={"id_token": _identity_token()})
    csrf_token = login_response.json()["csrf_token"]

    logout_response = client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": csrf_token})
    me_response = client.get("/api/v1/me")

    assert logout_response.status_code == 200
    assert me_response.status_code == 401


def test_expired_session_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_auth_env(monkeypatch, ttl_minutes=0)
    client = TestClient(app)
    login_response = client.post("/api/v1/auth/login", json={"id_token": _identity_token()})
    assert login_response.status_code == 200

    me_response = client.get("/api/v1/me")
    assert me_response.status_code == 401


def test_identity_header_is_not_trusted(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_auth_env(monkeypatch)
    client = TestClient(app)

    response = client.get("/api/v1/me", headers={"X-Owner-Subject": "owner-123"})

    assert response.status_code == 401


def test_login_rotates_existing_owner_sessions(monkeypatch: pytest.MonkeyPatch) -> None:
    _set_auth_env(monkeypatch)
    client = TestClient(app)

    first_login = client.post("/api/v1/auth/login", json={"id_token": _identity_token()})
    first_cookie = first_login.cookies.get(SESSION_COOKIE_NAME)
    second_login = client.post("/api/v1/auth/login", json={"id_token": _identity_token()})
    second_cookie = second_login.cookies.get(SESSION_COOKIE_NAME)

    assert first_cookie is not None
    assert second_cookie is not None
    assert first_cookie != second_cookie
    assert session_store.get_active(first_cookie) is None
