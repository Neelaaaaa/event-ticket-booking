
from app.core.config import settings
from app.db.database import SessionLocal
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService


def seed_admin_from_settings() -> None:
    """If ADMIN_EMAIL and ADMIN_PASSWORD are set, make sure that admin account exists."""
    if not (settings.admin_email and settings.admin_password):
        return

    db = SessionLocal()
    try:
        AuthService(UserRepository(db)).ensure_admin(
            settings.admin_email,
            settings.admin_password,
            settings.admin_name,
        )
    finally:
        db.close()
