"""
Application configuration loaded from environment variables.

Uses pydantic-settings for validation and .env loading.
Keeps secrets and URLs in one place; fails fast if required vars are missing.
"""

from typing import List
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated config from env and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Supabase (required) ---
    supabase_url: str
    supabase_service_role_key: str

    # --- Server ---
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_prefix: str = "/api"

    # --- Optional: webhook for triggering Dify/orchestrator when vitals are posted ---
    trigger_agents_webhook_url: str | None = None

    # --- CORS: comma-separated or JSON array ---
    cors_origins: List[str] = ["http://localhost:8000", "https://careorchestrator.bubbleapps.io"]

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: object) -> List[str]:
        if isinstance(v, list):
            return [str(x).strip() for x in v if x]
        if isinstance(v, str):
            return [x.strip() for x in v.split(",") if x.strip()]
        return ["http://localhost:8000"]


def get_settings() -> Settings:
    """Return validated settings; use this in app to avoid import-time side effects."""
    return Settings()
