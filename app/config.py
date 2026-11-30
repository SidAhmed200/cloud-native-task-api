from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEV_JWT_SECRET = "dev-only-insecure-secret-change-me-32b"  # noqa: S105 - rejected outside local/test


class Settings(BaseSettings):
    """Configuration read from environment variables (12-factor)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "cloud-native-task-api"
    environment: str = "local"
    database_url: str = "sqlite:///./tasks.db"
    jwt_secret: str = DEV_JWT_SECRET
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 30
    # The account registered with this email is granted the admin role.
    admin_email: str | None = None

    @model_validator(mode="after")
    def check_secret(self) -> "Settings":
        if self.environment not in {"local", "test"} and self.jwt_secret == DEV_JWT_SECRET:
            raise ValueError("JWT_SECRET must be set outside local development")
        if len(self.jwt_secret) < 32:
            raise ValueError("JWT_SECRET must be at least 32 characters long")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
