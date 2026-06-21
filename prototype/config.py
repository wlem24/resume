# ============================================================
# config.py — Application Settings
# ============================================================
# pydantic-settings reads configuration from two places,
# in order of priority (highest first):
#   1. Environment variables  (e.g. export SECRET_KEY=abc123)
#   2. The .env file          (in the same folder as this script)
#   3. The defaults defined below
#
# This means you can override any value without touching the code —
# just set an environment variable or edit .env.
# ============================================================

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central configuration for the application.

    How to override in .env file:
        SECRET_KEY=my-production-key
        DEBUG=true
    """

    # Name shown in the Swagger UI title
    app_name: str = "Resume Evaluator API"

    # SECURITY: Change this to a long random string in production!
    # Generate one with:  python -c "import secrets; print(secrets.token_hex(32))"
    secret_key: str = "change-me-in-production-use-a-long-random-string"

    # Not used yet — placeholder for when we add a real database
    database_url: str = "sqlite:///./app.db"

    # Set to True in development to see extra log output
    debug: bool = False

    # API key for external AI service (e.g. Anthropic/OpenAI)
    # Leave empty until Phase 7 when AI is integrated
    api_key: str = ""

    # pydantic-settings reads the .env file automatically
    # extra="allow" means unknown .env variables don't cause errors
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="allow",
    )


# @lru_cache() ensures we only read the .env file ONCE per server run.
# Every call to get_settings() returns the same cached instance.
@lru_cache()
def get_settings() -> Settings:
    return Settings()
