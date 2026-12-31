from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, LargeBinary, String, Text, false, func, true
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base, admin_engine, users_engine


class Registration(Base):
    __tablename__ = "registrations"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(150))
    # Always stored in lower case, so the unique constraint ignores case.
    email: Mapped[str] = mapped_column(String(254), unique=True)
    phone: Mapped[str] = mapped_column(String(16))
    department: Mapped[str] = mapped_column(String(100))
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # True for everyone in admin_db and false for everyone in endusers_db.
    is_admin: Mapped[bool] = mapped_column(Boolean, server_default=false())
    # Blocked people keep their data but cannot log in.
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=true())


class LoginSession(Base):
    __tablename__ = "login_sessions"

    token_hash: Mapped[bytes] = mapped_column(LargeBinary(32), primary_key=True)
    registration_id: Mapped[int] = mapped_column(
        ForeignKey("registrations.id", ondelete="CASCADE"), index=True
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class PasswordReset(Base):
    __tablename__ = "password_resets"

    token_hash: Mapped[bytes] = mapped_column(LargeBinary(32), primary_key=True)
    registration_id: Mapped[int] = mapped_column(
        ForeignKey("registrations.id", ondelete="CASCADE"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class SupportRequest(Base):
    __tablename__ = "support_requests"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Not a foreign key: the sender's account moves to admin_db if they become a super admin.
    registration_id: Mapped[int] = mapped_column(index=True)
    subject: Mapped[str] = mapped_column(String(150))
    message: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), server_default="Open", index=True)
    reply: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Announcement(Base):
    __tablename__ = "announcements"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150))
    body: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Activity(Base):
    __tablename__ = "activity_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    # A copy of the email, so the entry still makes sense if the account changes.
    actor_email: Mapped[str] = mapped_column(String(254))
    action: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


# Both databases have accounts with their own logins; the rest belongs to one of them.
ACCOUNT_TABLES = [Registration.__table__, LoginSession.__table__, PasswordReset.__table__]
ADMIN_TABLES = [*ACCOUNT_TABLES, Announcement.__table__, Activity.__table__]
USERS_TABLES = [*ACCOUNT_TABLES, SupportRequest.__table__]


def create_tables() -> None:
    Base.metadata.create_all(admin_engine, tables=ADMIN_TABLES)
    Base.metadata.create_all(users_engine, tables=USERS_TABLES)
