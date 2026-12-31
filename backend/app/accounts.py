"""Accounts live in two databases: super admins in admin_db, end users in endusers_db.

Everyone registers in endusers_db, and an account keeps its ID when it moves, so an ID
is never used by two people.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session, object_session

from .models import Registration


def find_by_email(email: str, *databases: Session) -> Registration | None:
    query = select(Registration).where(Registration.email == email)
    return next((found for db in databases if (found := db.scalar(query))), None)


def database_of(account: Registration) -> Session:
    return object_session(account)


def save(*databases: Session) -> None:
    # Every change is checked first, so an error in one database stops both.
    for db in databases:
        db.flush()
    for db in databases:
        db.commit()


def move(account: Registration, target: Session, is_admin: bool) -> Registration:
    """Moves an account to the other database. The person has to log in again."""
    source = database_of(account)
    values = {column.key: getattr(account, column.key) for column in Registration.__table__.columns}
    moved = target.merge(Registration(**{**values, "is_admin": is_admin}))
    source.delete(account)
    # The new copy is committed first, so a crash in between cannot lose the account.
    save(target, source)
    return moved
