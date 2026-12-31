import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import limiter
from app.database import admin_engine, get_admin_db, get_users_db, users_engine
from app.main import app
from app.models import create_tables


def rolled_back(engine):
    create_tables()
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()


@pytest.fixture
def admins():
    yield from rolled_back(admin_engine)


@pytest.fixture
def users():
    yield from rolled_back(users_engine)


@pytest.fixture
def client(admins, users):
    limiter.history.clear()
    app.dependency_overrides[get_admin_db] = lambda: admins
    app.dependency_overrides[get_users_db] = lambda: users
    yield TestClient(app)
    app.dependency_overrides.clear()
