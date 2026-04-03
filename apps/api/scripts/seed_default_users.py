from __future__ import annotations

from sqlalchemy import select

from app.core.config import settings
from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.user import Role, User


def seed_default_users() -> None:
    with SessionLocal() as db:
        roles = {
            "admin": "Administrador",
            "supervisor": "Supervisor",
            "agent": "Agente",
        }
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
                full_name="Administrador ATC",
                email=settings.admin_email,
                password_hash=get_password_hash(settings.admin_password),
                role_id=role_records["admin"].id,
            )
            db.add(admin)
            db.flush()

        supervisor = db.scalar(select(User).where(User.email == settings.default_supervisor_email))
        if not supervisor:
            supervisor = User(
                full_name="Supervisor Demo",
                email=settings.default_supervisor_email,
                password_hash=get_password_hash(settings.default_supervisor_password),
                role_id=role_records["supervisor"].id,
            )
            db.add(supervisor)
            db.flush()

        agent = db.scalar(select(User).where(User.email == settings.default_agent_email))
        if not agent:
            agent = User(
                full_name="Agente Demo",
                email=settings.default_agent_email,
                password_hash=get_password_hash(settings.default_agent_password),
                role_id=role_records["agent"].id,
                supervisor_id=supervisor.id,
            )
            db.add(agent)

        db.commit()


if __name__ == "__main__":
    seed_default_users()
