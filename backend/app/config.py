# ============================================================
# backend/app/config.py — Application Settings
# ============================================================
# pydantic-settings reads configuration from:
#   1. Environment variables (highest priority)
#   2. The .env file in the backend/ folder
#   3. The defaults defined below (lowest priority)
#
# extra="ignore" means unknown variables in .env (e.g. from a
# shared root .env file) are silently skipped instead of causing
# a ValidationError crash.
# ============================================================

from pathlib import Path
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

# Resolve the .env file relative to this file's location (backend/app/).
# This guarantees the correct .env is loaded regardless of where
# `uvicorn` is launched from.
_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    # Application identity
    app_name: str = "FastAPI React Starter"

    # SECURITY: Override this with a long random string in production.
    # Generate one with:
    #   python -c "import secrets; print(secrets.token_hex(32))"
    secret_key: str = "super-secret-key-change-me"

    # JWT token lifetime in minutes
    access_token_expire_minutes: int = 60

    # SQLite database path — absolute, computed relative to this file
    database_url: str = f"sqlite:///{Path(__file__).parent.parent / 'backend.db'}"

    # Allowed CORS origins — the React frontend must be in this list
    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),      # absolute path → works from any cwd
        env_file_encoding="utf-8",
        extra="ignore",               # FIX: silently skip unknown env vars
    )


@lru_cache()
def get_settings() -> Settings:
    """Return a cached Settings instance (reads .env once per server run)."""
    return Settings()