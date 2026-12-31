from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import Registration
from .security import hash_password

DEFAULT_ADMIN_EMAIL = "admin@gmail.com"
DEFAULT_ADMIN_PASSWORD = "admin@123"


def ensure_default_admin(admins: Session) -> bool:
    email_query = select(Registration).where(Registration.email == DEFAULT_ADMIN_EMAIL)
    existing = admins.scalar(email_query)
    if existing and existing.is_admin:
        return False

    if existing:
        raise RuntimeError(
            f"{DEFAULT_ADMIN_EMAIL} already exists in registration_db but is not a super admin."
        )
    admins.add(
        Registration(
            full_name="Default Admin",
            email=DEFAULT_ADMIN_EMAIL,
            phone="0000000000",
            department="IT",
            password_hash=hash_password(DEFAULT_ADMIN_PASSWORD),
            is_admin=True,
            is_active=True,
        )
    )
    try:
        admins.commit()
    except IntegrityError:
        admins.rollback()
        existing = admins.scalar(email_query)
        if existing and existing.is_admin:
            return False
        raise
    return True
