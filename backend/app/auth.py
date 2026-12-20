from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from threading import RLock
from typing import Annotated
from uuid import uuid4

import jwt
from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response, status
from jwt import InvalidTokenError
from pydantic import BaseModel

from app.config import Settings, get_settings

SESSION_COOKIE_NAME = "__Host-sb_session"


@dataclass(frozen=True)
class SessionRecord:
    session_id: str
    subject: str
    csrf_token: str
    expires_at: datetime
    revoked: bool


class SessionStore:
    def __init__(self) -> None:
        self._lock = RLock()
        self._sessions: dict[str, SessionRecord] = {}

    def create(self, subject: str, ttl_minutes: int) -> SessionRecord:
        now = datetime.now(UTC)
        expires_at = now + timedelta(minutes=ttl_minutes)
        session = SessionRecord(
            session_id=str(uuid4()),
            subject=subject,
            csrf_token=str(uuid4()),
            expires_at=expires_at,
            revoked=False,
        )
        with self._lock:
            self._sessions[session.session_id] = session
        return session

    def revoke(self, session_id: str) -> None:
        with self._lock:
            session = self._sessions.get(session_id)
            if session is None:
                return
            self._sessions[session_id] = SessionRecord(
                session_id=session.session_id,
                subject=session.subject,
                csrf_token=session.csrf_token,
                expires_at=session.expires_at,
                revoked=True,
            )

    def revoke_subject_sessions(self, subject: str) -> None:
        with self._lock:
            for session_id, session in list(self._sessions.items()):
                if session.subject != subject:
                    continue
                self._sessions[session_id] = SessionRecord(
                    session_id=session.session_id,
                    subject=session.subject,
                    csrf_token=session.csrf_token,
                    expires_at=session.expires_at,
                    revoked=True,
                )

    def get_active(self, session_id: str) -> SessionRecord | None:
        now = datetime.now(UTC)
        with self._lock:
            session = self._sessions.get(session_id)
            if session is None:
                return None
            if session.revoked:
                return None
            if session.expires_at <= now:
                return None
            return session

    def clear(self) -> None:
        with self._lock:
            self._sessions = {}


session_store = SessionStore()


class LoginRequest(BaseModel):
    id_token: str


class LoginResponse(BaseModel):
    csrf_token: str
    expires_at: datetime


class SessionInfoResponse(BaseModel):
    subject: str
    profile: str
    expires_at: datetime


def _assert_auth_configured(settings: Settings) -> None:
    missing: list[str] = []
    if not settings.auth_owner_subject:
        missing.append("AUTH_OWNER_SUBJECT")
    if not settings.auth_issuer:
        missing.append("AUTH_ISSUER")
    if not settings.auth_audience:
        missing.append("AUTH_AUDIENCE")
    if not settings.auth_test_jwt_secret:
        missing.append("AUTH_TEST_JWT_SECRET")
    if missing:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Authentication not configured: {', '.join(missing)}",
        )


def _verify_identity_token(identity_token: str, settings: Settings) -> str:
    _assert_auth_configured(settings)
    try:
        decoded = jwt.decode(
            identity_token,
            settings.auth_test_jwt_secret,
            algorithms=["HS256"],
            audience=settings.auth_audience,
            issuer=settings.auth_issuer,
            options={"require": ["sub", "exp", "iss", "aud"]},
        )
    except InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid identity token",
        ) from exc

    subject = decoded.get("sub")
    if not isinstance(subject, str) or not subject:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid identity subject",
        )
    if subject != settings.auth_owner_subject:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Identity subject is not authorized",
        )
    return subject


def get_current_session(request: Request) -> SessionRecord:
    session_id = request.cookies.get(SESSION_COOKIE_NAME)
    if session_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    session = session_store.get_active(session_id)
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or revoked",
        )
    return session


def require_csrf(
    session: Annotated[SessionRecord, Depends(get_current_session)],
    x_csrf_token: str | None = Header(default=None),
) -> SessionRecord:
    if x_csrf_token is None or x_csrf_token != session.csrf_token:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing CSRF token",
        )
    return session


router = APIRouter(prefix="/api/v1", tags=["auth"])


@router.post("/auth/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    response: Response,
    settings: Annotated[Settings, Depends(get_settings)],
) -> LoginResponse:
    subject = _verify_identity_token(payload.id_token, settings)
    session_store.revoke_subject_sessions(subject)
    session = session_store.create(subject=subject, ttl_minutes=settings.session_ttl_minutes)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=session.session_id,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
        max_age=max(settings.session_ttl_minutes, 0) * 60,
        path="/",
    )
    return LoginResponse(csrf_token=session.csrf_token, expires_at=session.expires_at)


@router.post("/auth/logout")
def logout(
    response: Response,
    session: Annotated[SessionRecord, Depends(require_csrf)],
) -> dict[str, str]:
    session_store.revoke(session.session_id)
    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")
    return {"status": "logged_out"}


@router.get("/me", response_model=SessionInfoResponse)
def get_me(
    session: Annotated[SessionRecord, Depends(get_current_session)],
) -> SessionInfoResponse:
    return SessionInfoResponse(
        subject=session.subject,
        profile="personal",
        expires_at=session.expires_at,
    )


@router.post("/protected/ping")
def protected_ping(_: Annotated[SessionRecord, Depends(require_csrf)]) -> dict[str, str]:
    return {"status": "ok"}
