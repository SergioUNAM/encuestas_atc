from __future__ import annotations

from sqlalchemy import select

from app.core.config import settings
from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.user import Role, User


def seed_default_users() -> None:
    with SessionLocal() as db:
        roles = {"admin": "Administrador"}
        role_records: dict[str, Role] = {}
        for code, name in roles.items():
            role = db.scalar(select(Role).where(Role.code == code))
            if not role:
                role = Role(code=code, name=name)
                db.add(role)
                db.flush()
            role_records[code] = role

        admin = db.scalar(select(User).where(User.email == settings.admin_email))
        if not admin:
            admin = User(
                full_name="Administrador Survey Builder",
                email=settings.admin_email,
                password_hash=get_password_hash(settings.admin_password),
                role_id=role_records["admin"].id,
            )
            db.add(admin)

        db.commit()


if __name__ == "__main__":
    seed_default_users()
