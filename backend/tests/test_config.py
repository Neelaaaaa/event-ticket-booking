from app.core.config import Settings


def test_postgres_url_is_switched_to_the_psycopg_driver():
    settings = Settings(database_url="postgresql://user:pass@host/db?sslmode=require")
    assert settings.database_url == "postgresql+psycopg://user:pass@host/db?sslmode=require"


def test_short_postgres_prefix_is_also_switched():
    settings = Settings(database_url="postgres://user:pass@host/db")
    assert settings.database_url == "postgresql+psycopg://user:pass@host/db"


def test_sqlite_url_is_left_unchanged():
    settings = Settings(database_url="sqlite:///./app.db")
    assert settings.database_url == "sqlite:///./app.db"