from app.core.exceptions import ConflictError
from app.core.security import hash_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, users: UserRepository):
        self.users = users

    def register(self, data: UserCreate) -> User:
        email = data.email.lower()
        if self.users.get_by_email(email):
            raise ConflictError("Email is already registered")

        user = User(
            name=data.name.strip(),
            email=email,
            hashed_password=hash_password(data.password),
            is_admin=False,  # nobody can make themselves admin by registering
        )
        return self.users.add(user)