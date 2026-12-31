"""Accounts and roles are stored together in registration_db."""

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, object_session

from .models import LoginSession, PasswordReset, Registration


def find_by_email(email: str, *databases: Session) -> Registration | None:
    query = select(Registration).where(Registration.email == email)
    return next((found for db in databases if (found := db.scalar(query))), None)


def database_of(account: Registration) -> Session:
    return object_session(account)


def save(*databases: Session) -> None:
    databases = tuple({id(database): database for database in databases}.values())
    for db in databases:
        db.flush()
    for db in databases:
        db.commit()


def move(account: Registration, is_admin: bool) -> Registration:
    """Changes an account's role and signs it out everywhere."""
    source = database_of(account)
    account.is_admin = is_admin
    for table in (LoginSession, PasswordReset):
        source.execute(delete(table).where(table.registration_id == account.id))
    source.commit()
    return account
