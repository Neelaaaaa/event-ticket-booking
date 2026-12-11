
"""
Creates an admin user, or makes an existing user an admin.

Run from the backend folder:
    python -m app.scripts.create_admin --email admin@eventhub.com --password admin123 --name "Admin"
"""
import argparse

from app import models  # noqa: F401  (registers all tables)
from app.core.security import hash_password
from app.db.database import Base, SessionLocal, engine
from app.models.user import User
from app.repositories.user_repository import UserRepository


def main() -> None:
    parser = argparse.ArgumentParser(description="Create or promote an admin user")
    parser.add_argument("--email", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--name", default="Admin")
    args = parser.parse_args()

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        users = UserRepository(db)
        email = args.email.lower()
        existing = users.get_by_email(email)
        if existing:
            existing.is_admin = True
            db.commit()
            print(f"{email} is now an admin.")
        else:
            users.add(
                User(
                    name=args.name,
                    email=email,
                    hashed_password=hash_password(args.password),
                    is_admin=True,
                )
            )
            print(f"Admin {email} created.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
