"""Single-athlete JWT helpers for the thin root FastAPI app (main.py).

Deliberately independent of backend/ SQLAlchemy multi-user auth.
"""

from __future__ import annotations

import os
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7
ATHLETE_SUB = "athlete"

_bearer = HTTPBearer(auto_error=False)


def is_production() -> bool:
    env = (os.getenv("AEROSYNC_ENV") or os.getenv("ENV") or "").strip().lower()
    return env in {"prod", "production"}


def resolve_jwt_secret() -> str:
    """Prefer JWT_SECRET; in non-prod fall back to a gitignored local file."""
    configured = (os.getenv("JWT_SECRET") or "").strip()
    if configured:
        return configured
    if is_production():
        raise RuntimeError("JWT_SECRET must be set when AEROSYNC_ENV/ENV is production")

    secret_path = Path(__file__).resolve().parent / ".jwt_secret_local"
    if secret_path.exists():
        existing = secret_path.read_text(encoding="utf-8").strip()
        if existing:
            try:
                os.chmod(secret_path, 0o600)
            except OSError:
                pass
            return existing

    generated = secrets.token_hex(32)
    fd = os.open(str(secret_path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(generated + "\n")
    return generated


def _athlete_password() -> str:
    return (os.getenv("AEROSYNC_ATHLETE_PASSWORD") or "").strip()


def verify_athlete_password(password: str) -> bool:
    expected = _athlete_password()
    if not expected:
        return False
    # compare_digest on str rejects non-ASCII; compare UTF-8 bytes instead.
    return secrets.compare_digest(
        password.encode("utf-8"),
        expected.encode("utf-8"),
    )


def athlete_password_configured() -> bool:
    return bool(_athlete_password())


def create_access_token(
    *,
    expires_delta: Optional[timedelta] = None,
    extra: Optional[dict[str, Any]] = None,
) -> str:
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload: dict[str, Any] = {"sub": ATHLETE_SUB, "exp": expire}
    if extra:
        payload.update(extra)
    return jwt.encode(payload, resolve_jwt_secret(), algorithm=ALGORITHM)


def require_athlete(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
) -> dict[str, Any]:
    """Require a valid single-athlete Bearer JWT on protected routes."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise credentials_exception
    try:
        secret = resolve_jwt_secret()
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="JWT_SECRET must be configured in production",
        ) from exc
    try:
        payload = jwt.decode(
            credentials.credentials,
            secret,
            algorithms=[ALGORITHM],
        )
        if payload.get("sub") != ATHLETE_SUB:
            raise credentials_exception
    except jwt.PyJWTError as exc:
        raise credentials_exception from exc
    return payload
