import os
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

REGISTRATION_DB = os.getenv("DB_NAME") or "registration_db"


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


engine = create_engine(database_url(REGISTRATION_DB), pool_pre_ping=True)
SessionLocal = sessionmaker(engine)


class Base(DeclarativeBase):
    pass


def get_session():
    with SessionLocal() as session:
        yield session


AdminDb = Annotated[Session, Depends(get_session)]
UsersDb = Annotated[Session, Depends(get_session)]
