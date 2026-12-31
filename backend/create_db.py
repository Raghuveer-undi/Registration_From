"""Creates the PostgreSQL database if it does not exist yet."""

from sqlalchemy import create_engine, text

from app.database import REGISTRATION_DB, database_url

engine = create_engine(database_url("postgres"), isolation_level="AUTOCOMMIT")
quote = engine.dialect.identifier_preparer.quote
name = REGISTRATION_DB
with engine.connect() as connection:
    exists = connection.scalar(
        text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": name}
    )
    if not exists:
        connection.execute(text(f"CREATE DATABASE {quote(name)}"))
    print(f"Database {name} {'already exists' if exists else 'created'}.")
