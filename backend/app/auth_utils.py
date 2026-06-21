# ============================================================
# backend/app/auth_utils.py — Authentication Utilities
# ============================================================
# This module provides:
#   - hash_password()       — bcrypt hash for storage
#   - verify_password()     — check plain vs hash
#   - create_access_token() — build a signed JWT
#   - get_current_user()    — FastAPI dependency for protected routes
#
# FIX applied: Replaced `datetime.utcnow()` with
#   `datetime.now(timezone.utc)` — the new timezone-aware form
#   required since Python 3.12 deprecated the naive utcnow().
# ============================================================

from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from .config import get_settings
from .crud import get_user_by_email
from .database import get_db

settings = get_settings()
SECRET_KEY = settings.secret_key
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

# Reads the Bearer token from the Authorization header on every request.
# tokenUrl is only a Swagger UI hint — it does not change the login logic.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# CryptContext manages bcrypt hashing.
# bcrypt is intentionally slow to resist brute-force attacks.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a plain-text password with bcrypt. Never store the plain version."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Return True if plain_password matches the stored bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(subject: str, expires_delta: Optional[timedelta] = None) -> str:
    """
    Build and sign a JWT token.

    Args:
        subject: typically the user's email — stored in the "sub" claim
        expires_delta: override the default expiry if needed

    Returns:
        A signed JWT string the client stores and sends back on every request.
    """
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload = {
        "sub": subject,   # "sub" = subject (who the token belongs to)
        "exp": expire,    # "exp" = expiry timestamp
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    """
    FastAPI dependency that protects routes requiring authentication.

    Raises HTTP 401 if:
      - No token is provided
      - The token signature is invalid (tampered or wrong key)
      - The token has expired
      - The user in the token no longer exists in the database

    Usage:
        @router.get("/protected")
        def protected(current_user = Depends(get_current_user)):
            return {"user": current_user.email}
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str | None = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        # Catches: expired tokens, bad signature, malformed token
        raise credentials_exception

    # Confirm the user still exists (they might have been deleted after login)
    user = get_user_by_email(db, email)
    if user is None:
        raise credentials_exception

    return user
