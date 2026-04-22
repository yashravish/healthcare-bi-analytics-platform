"""Application configuration loaded from environment variables."""

from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Healthcare BI & Analytics Platform"
    environment: str = Field(default="development")
    api_v1_prefix: str = "/api/v1"

    database_url: str = Field(
        default="postgresql+psycopg2://hbi:hbi@localhost:5432/hbi",
        description="SQLAlchemy database URL",
    )

    jwt_secret: str = Field(default="change-me-in-production-please")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 8

    cors_origins: List[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    ml_model_path: str = "app/ml/artifacts/readmission_model.joblib"


@lru_cache
def get_settings() -> Settings:
    return Settings()
