import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app import main
from app.bootstrap import DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_PASSWORD, ensure_default_admin
from app.database import Base
from app.models import Registration
from app.security import hash_password, verify_password


@pytest.fixture
def admin_session(tmp_path):
    engine = create_engine(f"sqlite:///{(tmp_path / 'registration.sqlite3').as_posix()}")
    Base.metadata.create_all(engine, tables=[Registration.__table__])
    with sessionmaker(engine)() as session:
        yield session
    engine.dispose()


def test_seeds_default_admin_with_hashed_password(admin_session):
    assert ensure_default_admin(admin_session) is True

    admin = admin_session.scalar(
        select(Registration).where(Registration.email == DEFAULT_ADMIN_EMAIL)
    )
    assert admin.is_admin is True
    assert verify_password(DEFAULT_ADMIN_PASSWORD, admin.password_hash)
    assert admin.password_hash != DEFAULT_ADMIN_PASSWORD


def test_app_startup_creates_default_admin(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{(tmp_path / 'startup.sqlite3').as_posix()}")
    Base.metadata.create_all(engine, tables=[Registration.__table__])
    sessions = sessionmaker(engine)
    monkeypatch.setattr(main, "create_tables", lambda: None)
    monkeypatch.setattr(main, "SessionLocal", sessions)

    with TestClient(main.app) as client:
        assert client.get("/docs").status_code == 200

    with sessions() as session:
        admin = session.scalar(
            select(Registration).where(Registration.email == DEFAULT_ADMIN_EMAIL)
        )
    assert admin is not None
    assert verify_password(DEFAULT_ADMIN_PASSWORD, admin.password_hash)
    engine.dispose()


def test_existing_admin_password_is_not_reset(admin_session):
    admin_session.add(
        Registration(
            full_name="Default Admin",
            email=DEFAULT_ADMIN_EMAIL,
            phone="0000000000",
            department="IT",
            password_hash=hash_password("changed-password"),
            is_admin=True,
        )
    )
    admin_session.flush()

    assert ensure_default_admin(admin_session) is False
    admin = admin_session.scalar(
        select(Registration).where(Registration.email == DEFAULT_ADMIN_EMAIL)
    )
    assert verify_password("changed-password", admin.password_hash)
    assert not verify_password(DEFAULT_ADMIN_PASSWORD, admin.password_hash)


def test_adds_default_admin_without_overwriting_another_admin(admin_session):
    admin_session.add(
        Registration(
            full_name="Existing Admin",
            email="existing.admin@example.com",
            phone="0000000000",
            department="IT",
            password_hash=hash_password("changed-password"),
            is_admin=True,
        )
    )
    admin_session.flush()

    assert ensure_default_admin(admin_session) is True
    default_admin = admin_session.scalar(
        select(Registration).where(Registration.email == DEFAULT_ADMIN_EMAIL)
    )
    assert default_admin.is_admin is True


def test_does_not_promote_existing_user_with_default_admin_email(admin_session):
    admin_session.add(
        Registration(
            full_name="Existing User",
            email=DEFAULT_ADMIN_EMAIL,
            phone="0000000000",
            department="IT",
            password_hash=hash_password("changed-password"),
        )
    )
    admin_session.flush()

    with pytest.raises(RuntimeError, match="already exists in registration_db"):
        ensure_default_admin(admin_session)
