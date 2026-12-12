
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings. Values can be overridden by a .env file or environment variables."""

    database_url: str = "sqlite:///./app.db"
    jwt_secret_key: str = "dev-only-secret-key-change-this-in-production-123456"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_origins: list[str] = ["http://localhost:5173"]

    # Optional: if both are set, this admin account is created or promoted at startup
    admin_email: str | None = None
    admin_password: str | None = None
    admin_name: str = "Admin"

    model_config = SettingsConfigDict(env_file=".env")

    @field_validator("database_url")
    @classmethod
    def use_psycopg_driver(cls, url: str) -> str:
        """Convert PostgreSQL URLs to use the psycopg driver."""
        for prefix in ("postgres://", "postgresql://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url[len(prefix):]
        return url


settings = Settings()
