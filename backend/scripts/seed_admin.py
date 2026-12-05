import os

from pydantic import ValidationError
from sqlalchemy import select

from app import crypto, security
from app.db import SessionLocal
from app.models import User
from app.schemas import NewAccount

ADMIN_ID = "@ADMIN"


def main():
    email = os.getenv("ADMIN_EMAIL", "").strip()
    password = os.getenv("ADMIN_PASSWORD", "")
    if not email or not password:
        print("set ADMIN_EMAIL and ADMIN_PASSWORD in .env first")
        raise SystemExit(1)
    try:
        acc = NewAccount(email=email, password=password)
    except ValidationError as e:
        print("invalid admin details:", "; ".join(x["msg"] for x in e.errors()))
        raise SystemExit(1)
    db = SessionLocal()
    if db.scalar(select(User.id).where(User.role == "admin")) is not None:
        print("an admin already exists, nothing to do")
        return
    db.add(
        User(
            email=acc.email,
            password_hash=security.hash_password(acc.password),
            role="admin",
            is_approved=True,
            student_id_enc=crypto.encrypt_text(ADMIN_ID),
            student_id_hash=crypto.blind_index(ADMIN_ID),
        )
    )
    db.commit()
    print("admin created:", acc.email)
    print("now remove ADMIN_PASSWORD from .env")


if __name__ == "__main__":
    main()
