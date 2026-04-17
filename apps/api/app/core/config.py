from __future__ import annotations

from urllib.parse import urlsplit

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

    def cors_allowed_origins(self) -> list[str]:
        origins = {self.frontend_url.rstrip("/")}
        parsed = urlsplit(self.frontend_url)
        if parsed.scheme and parsed.port and parsed.hostname in {"localhost", "127.0.0.1"}:
            alternate_host = "127.0.0.1" if parsed.hostname == "localhost" else "localhost"
            origins.add(f"{parsed.scheme}://{alternate_host}:{parsed.port}")
        return sorted(origins)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()
