
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings. Values can be overridden by a .env file or environment variables."""

    database_url: str = "sqlite:///./app.db"
    jwt_secret_key: str = "dev-only-secret-key-change-this-in-production-123456"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_origins: list[str] = ["http://localhost:5173"]

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
