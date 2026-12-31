import os
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

ADMIN_DB = os.getenv("ADMIN_DB_NAME") or "admin_db"
USERS_DB = os.getenv("USERS_DB_NAME") or "endusers_db"


def database_url(name: str) -> URL:
    # URL.create escapes special characters in the password.
    return URL.create(
        "postgresql+psycopg",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD") or None,
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=name,
    )


admin_engine = create_engine(database_url(ADMIN_DB), pool_pre_ping=True)
users_engine = create_engine(database_url(USERS_DB), pool_pre_ping=True)
AdminSession = sessionmaker(admin_engine)
UsersSession = sessionmaker(users_engine)


class Base(DeclarativeBase):
    pass


def get_admin_db():
    with AdminSession() as session:
        yield session


def get_users_db():
    with UsersSession() as session:
        yield session


AdminDb = Annotated[Session, Depends(get_admin_db)]
UsersDb = Annotated[Session, Depends(get_users_db)]
