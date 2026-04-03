from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Survey Builder API"
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://atc_user:atc_password@localhost:5432/atc_encuestas"
    jwt_secret_key: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 720
    frontend_url: str = "http://localhost:5140"
    admin_email: str = "admin@surveybuilder.example.com"
    admin_password: str = "Admin123!"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()
