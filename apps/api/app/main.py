from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.api.routes import auth, customers, dashboard, public_surveys, responses, survey_links, survey_templates, surveys
from app.core.config import settings
from app.core.security import get_password_hash
from app.db.base import Base
from app.db.session import SessionLocal, engine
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


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_default_users()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5140"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = "/api/v1"
app.include_router(auth.router, prefix=api_prefix)
app.include_router(customers.router, prefix=api_prefix)
app.include_router(surveys.router, prefix=api_prefix)
app.include_router(survey_templates.router, prefix=api_prefix)
app.include_router(survey_links.router, prefix=api_prefix)
app.include_router(responses.router, prefix=api_prefix)
app.include_router(dashboard.router, prefix=api_prefix)
app.include_router(public_surveys.router, prefix=api_prefix)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
