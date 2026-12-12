
from app.core.exceptions import AuthenticationError, ConflictError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserLogin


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

    def login(self, data: UserLogin) -> str:
        user = self.users.get_by_email(data.email.lower())

        # Same message for both cases so attackers can't guess which emails exist
        if user is None or not verify_password(data.password, user.hashed_password):
            raise AuthenticationError("Invalid email or password")

        return create_access_token(user.id, user.is_admin)

    def ensure_admin(self, email: str, password: str, name: str = "Admin") -> User:
        """Creates an admin, or promotes an existing user to admin.
        An existing user's password is never changed."""
        email = email.lower()
        user = self.users.get_by_email(email)

        if user is None:
            return self.users.add(
                User(
                    name=name,
                    email=email,
                    hashed_password=hash_password(password),
                    is_admin=True,
                )
            )

        if not user.is_admin:
            user.is_admin = True
            user = self.users.add(user)

        return user
