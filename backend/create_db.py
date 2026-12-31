"""Creates the PostgreSQL database named in .env if it does not exist yet."""

from sqlalchemy import create_engine, text

from app.database import database_url

name = database_url().database
engine = create_engine(database_url("postgres"), isolation_level="AUTOCOMMIT")
with engine.connect() as connection:
    exists = connection.scalar(
        text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": name}
    )
    if exists:
        print(f"Database {name} already exists.")
    else:
        connection.execute(text(f"CREATE DATABASE {engine.dialect.identifier_preparer.quote(name)}"))
        print(f"Created database {name}.")
