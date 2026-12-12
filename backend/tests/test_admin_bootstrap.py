
from app.core.security import verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate
from app.services.auth_service import AuthService


def make_service(db_session) -> AuthService:
    return AuthService(UserRepository(db_session))


def test_ensure_admin_creates_a_new_admin(db_session):
    user = make_service(db_session).ensure_admin("Admin@EventHub.com", "secret123", "Admin")

    assert user.email == "admin@eventhub.com"
    assert user.is_admin is True
    assert verify_password("secret123", user.hashed_password)


def test_ensure_admin_promotes_existing_user_without_changing_their_password(db_session):
    service = make_service(db_session)
    service.register(UserCreate(name="Neela", email="admin@eventhub.com", password="original1"))

    promoted = service.ensure_admin("admin@eventhub.com", "different-password")

    assert promoted.is_admin is True
    assert verify_password("original1", promoted.hashed_password)


def test_ensure_admin_is_safe_to_run_twice(db_session):
    service = make_service(db_session)

    first = service.ensure_admin("admin@eventhub.com", "secret123")
    second = service.ensure_admin("admin@eventhub.com", "secret123")

    assert first.id == second.id
    assert db_session.query(User).count() == 1
