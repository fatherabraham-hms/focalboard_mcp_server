from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment configuration for the MCP server and HTTP client."""

    model_config = SettingsConfigDict(
        env_prefix="FOCALBOARD_",
        env_file=".env",
        extra="ignore",
    )

    base_url: str = Field(
        default="http://localhost:8000",
        description="Focalboard server origin (no trailing path).",
    )
    token: str | None = Field(
        default=None,
        description="Session token for Authorization: Bearer (after login or single-user mode).",
    )
    mattermost_user_id: str | None = Field(
        default=None,
        description="If set, send Mattermost-User-Id for plugin deployments instead of/in addition to Bearer.",
    )
    timeout_seconds: float = Field(default=120.0, ge=1.0)


@lru_cache
def get_settings() -> Settings:
    return Settings()
