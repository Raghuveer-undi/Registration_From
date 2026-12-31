import os
import time
from datetime import UTC, datetime, timedelta
from threading import Lock
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Cookie, Depends, HTTPException, Response
from sqlalchemy import delete, select

from . import mailer
from .accounts import database_of, find_by_email
from .database import AdminDb, UsersDb
from .models import LoginSession, PasswordReset, Registration
from .responses import failure
from .schemas import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    Profile,
    RegistrationRead,
    ResetPasswordRequest,
)
from .security import hash_password, hash_token, new_token, verify_password

COOKIE = "registration_session"
SESSION_LIFETIME = timedelta(hours=12)
RESET_LIFETIME = timedelta(minutes=30)
RESET_INTERVAL = timedelta(minutes=1)
APP_URL = (os.getenv("APP_URL") or "http://localhost:5173").rstrip("/")
# Checked when the email is unknown, so both cases take equally long.
UNKNOWN_USER_HASH = hash_password(new_token())

router = APIRouter(prefix="/api/auth")


class LoginLimiter:
    """Allows a few attempts per email, to stop password guessing. Kept in memory."""

    def __init__(self, attempts: int = 10, seconds: int = 15 * 60):
        self.attempts, self.seconds = attempts, seconds
        self.history: dict[str, list[float]] = {}
        self.lock = Lock()

    def allow(self, email: str) -> bool:
        now = time.monotonic()
        with self.lock:
            self.history = {
                key: recent
                for key, times in self.history.items()
                if (recent := [t for t in times if now - t < self.seconds])
            }
            times = self.history.setdefault(email, [])
            if len(times) >= self.attempts:
                return False
            times.append(now)
            return True

    def clear(self, email: str) -> None:
        with self.lock:
            self.history.pop(email, None)


limiter = LoginLimiter()


@router.post("/login", response_model=RegistrationRead)
def login(data: LoginRequest, response: Response, admins: AdminDb, users: UsersDb):
    if not limiter.allow(data.email):
        return failure(429, "Too many attempts. Wait 15 minutes or reset your password.")
    user = find_by_email(data.email, admins, users)
    valid = verify_password(data.password, user.password_hash if user else UNKNOWN_USER_HASH)
    if not user or not valid:
        return failure(401, "Email or password is incorrect.")
    limiter.clear(data.email)
    # Only said after a correct password, so it reveals nothing to a stranger.
    if not user.is_active:
        return failure(403, "This account is blocked. Contact the super admin.")

    session = database_of(user)
    now = datetime.now(UTC)
    token = new_token()
    session.execute(delete(LoginSession).where(LoginSession.expires_at <= now))
    session.add(
        LoginSession(
            token_hash=hash_token(token),
            registration_id=user.id,
            expires_at=now + SESSION_LIFETIME,
        )
    )
    session.commit()
    response.set_cookie(
        COOKIE,
        token,
        max_age=int(SESSION_LIFETIME.total_seconds()),
        httponly=True,
        samesite="lax",
        secure=APP_URL.startswith("https://"),
    )
    return user


def current_user(
    admins: AdminDb, users: UsersDb, token: Annotated[str | None, Cookie(alias=COOKIE)] = None
):
    if not token:
        raise HTTPException(401, "Not signed in.")
    query = (
        select(Registration)
        .join(LoginSession, LoginSession.registration_id == Registration.id)
        .where(
            LoginSession.token_hash == hash_token(token),
            LoginSession.expires_at > datetime.now(UTC),
            Registration.is_active,
        )
    )
    user = admins.scalar(query) or users.scalar(query)
    if not user:
        raise HTTPException(401, "Not signed in.")
    return user


CurrentUser = Annotated[Registration, Depends(current_user)]


def super_admin(user: CurrentUser) -> Registration:
    if not user.is_admin:
        raise HTTPException(403, "Only super admins can open this.")
    return user


def end_user(user: CurrentUser) -> Registration:
    if user.is_admin:
        raise HTTPException(403, "Only end users can open this.")
    return user


SuperAdmin = Annotated[Registration, Depends(super_admin)]
EndUser = Annotated[Registration, Depends(end_user)]


@router.get("/me", response_model=RegistrationRead)
def my_account(user: CurrentUser):
    return user


@router.put("/profile", response_model=RegistrationRead)
def change_profile(data: Profile, user: CurrentUser):
    user.full_name, user.phone = data.full_name, data.phone
    database_of(user).commit()
    return user


@router.post("/change-password")
def change_password(
    data: ChangePasswordRequest,
    user: CurrentUser,
    token: Annotated[str | None, Cookie(alias=COOKIE)] = None,
):
    if not limiter.allow(user.email):
        return failure(429, "Too many attempts. Wait 15 minutes and try again.")
    if not verify_password(data.current_password, user.password_hash):
        message = "The current password is incorrect."
        return failure(400, message, {"current_password": message})
    session = database_of(user)
    user.password_hash = hash_password(data.password)
    # Stay signed in here, but sign out everywhere else.
    session.execute(
        delete(LoginSession).where(
            LoginSession.registration_id == user.id,
            LoginSession.token_hash != hash_token(token),
        )
    )
    session.commit()
    limiter.clear(user.email)
    return {"message": "Your password has been changed."}


@router.post("/logout", status_code=204)
def logout(
    response: Response,
    admins: AdminDb,
    users: UsersDb,
    token: Annotated[str | None, Cookie(alias=COOKIE)] = None,
):
    if token:
        for session in (admins, users):
            session.execute(
                delete(LoginSession).where(LoginSession.token_hash == hash_token(token))
            )
            session.commit()
    response.delete_cookie(COOKIE)


@router.post("/forgot-password")
def forgot_password(
    data: ForgotPasswordRequest, tasks: BackgroundTasks, admins: AdminDb, users: UsersDb
):
    now = datetime.now(UTC)
    user = find_by_email(data.email, admins, users)
    session = user and database_of(user)
    recent = user and session.scalar(
        select(PasswordReset).where(
            PasswordReset.registration_id == user.id,
            PasswordReset.created_at > now - RESET_INTERVAL,
        )
    )
    if user and user.is_active and not recent:
        token = new_token()
        session.execute(delete(PasswordReset).where(PasswordReset.registration_id == user.id))
        session.add(
            PasswordReset(
                token_hash=hash_token(token),
                registration_id=user.id,
                created_at=now,
                expires_at=now + RESET_LIFETIME,
            )
        )
        session.commit()
        # After the # so that the token is never sent to a server or its logs.
        link = f"{APP_URL}/reset-password#token={token}"
        tasks.add_task(mailer.send_reset_link, user.email, link)
    # The same answer either way, so nobody can test which emails are registered here.
    return {"message": "If this email is registered, a reset link is on its way."}


@router.post("/reset-password")
def reset_password(data: ResetPasswordRequest, admins: AdminDb, users: UsersDb):
    # Deleting the row while reading it means a link can only be used once.
    used = (
        delete(PasswordReset)
        .where(
            PasswordReset.token_hash == hash_token(data.token),
            PasswordReset.expires_at > datetime.now(UTC),
        )
        .returning(PasswordReset.registration_id)
    )
    for session in (admins, users):
        if (user_id := session.scalar(used)) is not None:
            break
    else:
        return failure(400, "This reset link has expired or was already used. Request a new one.")
    user = session.get_one(Registration, user_id)
    user.password_hash = hash_password(data.password)
    # Sign out everywhere, in case someone else knew the old password.
    session.execute(delete(LoginSession).where(LoginSession.registration_id == user_id))
    session.commit()
    limiter.clear(user.email)
    return {"message": "Your password has been changed."}
