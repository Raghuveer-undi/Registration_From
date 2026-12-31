import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import limiter
from app.database import engine, get_session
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
def session():
    yield from rolled_back(engine)


@pytest.fixture
def admins(session):
    return session


@pytest.fixture
def users(session):
    return session


@pytest.fixture
def client(session):
    limiter.history.clear()
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()
