from __future__ import annotations

from collections.abc import Generator
from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.security import get_password_hash
from app.db.base import Base
from app.db.session import get_db
import app.main as main_module
from app.models.user import Role, User

app = main_module.app

SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, class_=Session)


def override_get_db() -> Generator[Session, None, None]:
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()

    admin_role = Role(code="admin", name="Administrador")
    supervisor_role = Role(code="supervisor", name="Supervisor")
    agent_role = Role(code="agent", name="Agente")
    session.add_all([admin_role, supervisor_role, agent_role])
    session.flush()

    admin = User(
        full_name="Admin Test",
        email="admin@test.example.com",
        password_hash=get_password_hash("Admin123!"),
        role_id=admin_role.id,
    )
    supervisor = User(
        full_name="Supervisor Test",
        email="supervisor@test.example.com",
        password_hash=get_password_hash("Supervisor123!"),
        role_id=supervisor_role.id,
    )
    session.add(supervisor)
    session.flush()
    agent = User(
        full_name="Agente Test",
        email="agente@test.example.com",
        password_hash=get_password_hash("Agente123!"),
        role_id=agent_role.id,
        supervisor_id=supervisor.id,
    )
    session.add_all([admin, agent])
    session.commit()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    app.dependency_overrides[get_db] = override_get_db
    main_module.engine = engine
    main_module.SessionLocal = TestingSessionLocal
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
