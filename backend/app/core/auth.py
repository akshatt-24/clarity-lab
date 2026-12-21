"""Clerk JWT verification and the current-user dependency."""
import logging
from functools import lru_cache

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.db.database import get_db
from backend.app.models.user import User
from backend.app.repositories.user_repository import create_user, get_by_clerk_id

logger = logging.getLogger(__name__)
bearer = HTTPBearer(auto_error=False)


@lru_cache
def _jwk_client() -> PyJWKClient:
    url = f"{settings.clerk_issuer}/.well-known/jwks.json"
    logger.info("Clerk JWKS URL: %s", url)
    return PyJWKClient(url, cache_keys=True, headers={"User-Agent": "claritylab-api"})


def _signing_key(token: str):
    return _jwk_client().get_signing_key_from_jwt(token).key


def _get_or_create(db: Session, clerk_id: str) -> User:
    user = get_by_clerk_id(db, clerk_id)
    if user:
        return user
    try:
        # Placeholder email: works with databases created before email became optional.
        return create_user(db, clerk_id=clerk_id, email=f"{clerk_id}@users.claritylab.local")
    except IntegrityError:
        db.rollback()
        user = get_by_clerk_id(db, clerk_id)  # two first requests may have raced
        if user is None:
            raise
        return user


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    if not settings.clerk_issuer:
        if settings.auth_disabled:
            return _get_or_create(db, "local-dev-user")
        raise HTTPException(503, "Authentication is not configured on the server")
    if creds is None:
        raise HTTPException(401, "Not authenticated")
    try:
        claims = jwt.decode(
            creds.credentials,
            _signing_key(creds.credentials),
            algorithms=["RS256"],
            issuer=settings.clerk_issuer,
            options={"require": ["exp", "sub"], "verify_aud": False},
            leeway=30,  # tolerate small clock differences
        )
    except Exception as exc:
        logger.warning("Rejected token: %s: %s", type(exc).__name__, exc)
        raise HTTPException(401, "Invalid or expired token")
    azp = claims.get("azp")
    if azp and azp.rstrip("/") not in settings.cors_origins:
        logger.warning("Rejected token: azp %r is not in CORS_ORIGINS %s", azp, settings.cors_origins)
        raise HTTPException(401, "Invalid token origin")
    return _get_or_create(db, claims["sub"])
