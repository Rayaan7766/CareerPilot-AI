"""Application configuration.

All runtime configuration flows through this single `Settings` object, sourced
from environment variables (and a local `.env` file in development). Nothing
else in the codebase should call `os.environ` directly — that keeps every
config value discoverable in one place and trivially mockable in tests.
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- App ---
    APP_NAME: str = "CareerPilot AI"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: Literal["local", "test", "staging", "production"] = "local"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # --- CORS ---
    # Comma-separated in the environment, e.g.
    # CORS_ORIGINS=http://localhost:5173,https://app.example.com
    #
    # NOTE: this is deliberately `str`, not `list[str]`. pydantic-settings
    # tries to JSON-decode any list-typed field read from the environment
    # *before* any `field_validator` gets a chance to run, so a plain
    # comma-separated value in `.env` raises a `SettingsError` at import
    # time. Keeping the raw field a string and exposing a computed
    # `cors_origins` property sidesteps that entirely.
    CORS_ORIGINS: str = "http://localhost:5173"

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    # --- Database ---
    DATABASE_URL: str = "postgresql+asyncpg://careerpilot:careerpilot@localhost:5432/careerpilot"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    DATABASE_ECHO: bool = False

    # --- Redis ---
    REDIS_URL: str = "redis://localhost:6379/0"

    # --- Logging ---
    LOG_LEVEL: str = "INFO"
    LOG_JSON: bool = True

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor.

    Using `lru_cache` means `Settings()` (which reads the environment and
    parses `.env`) only runs once per process, while `app.dependency_overrides`
    in tests can still swap `get_settings` for a fixture-built instance.
    """
    return Settings()


settings = get_settings()
