
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app import models  # noqa: F401  (makes sure all tables are registered)
from app.core.security import hash_password
from app.db.database import Base, get_db, make_engine
from app.main import app
from app.models.user import User

TEST_DATABASE_URL = "sqlite:///./test.db"
test_engine = make_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)

DEFAULT_PASSWORD = "secret123"


@pytest.fixture
def db_session():
    """Fresh, empty database for every single test."""
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client(db_session):
    """API client that uses the test database instead of the real one."""

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def _create_user_and_login(client, db_session, email: str, is_admin: bool) -> dict:
    """Creates a user directly in the DB, logs in through the API, returns auth headers."""
    user = User(
        name="Test User",
        email=email,
        hashed_password=hash_password(DEFAULT_PASSWORD),
        is_admin=is_admin,
    )
    db_session.add(user)
    db_session.commit()
    response = client.post("/api/auth/login", json={"email": email, "password": DEFAULT_PASSWORD})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def user_headers(client, db_session):
    return _create_user_and_login(client, db_session, "user@testmail.com", is_admin=False)


@pytest.fixture
def admin_headers(client, db_session):
    return _create_user_and_login(client, db_session, "admin@testmail.com", is_admin=True)

@pytest.fixture
def other_user_headers(client, db_session):
    return _create_user_and_login(
        client, db_session, "other@testmail.com", is_admin=False
    )
