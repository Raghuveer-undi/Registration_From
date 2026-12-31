from collections import Counter
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, func, or_, select
from sqlalchemy.exc import IntegrityError

from .accounts import database_of, find_by_email, move, save
from .activity import record
from .auth import SuperAdmin, super_admin
from .database import AdminDb, UsersDb
from .listing import PageNumber, RecordId, list_page
from .models import Activity, LoginSession, PasswordReset, Registration, SupportRequest
from .responses import email_taken, failure
from .schemas import (
    Access,
    ActivityRead,
    Page,
    RegistrationDetails,
    RegistrationRead,
    Summary,
)

# The dependency here protects every route in this file.
router = APIRouter(prefix="/api/admin", dependencies=[Depends(super_admin)])


def find(admins: AdminDb, users: UsersDb, registration_id: RecordId) -> Registration:
    registration = users.get(Registration, registration_id) or admins.get(
        Registration, registration_id
    )
    if not registration:
        raise HTTPException(404, "This registration does not exist.")
    return registration


Found = Annotated[Registration, Depends(find)]


@router.get("/summary", response_model=Summary)
def summary(admins: AdminDb, users: UsersDb):
    week_ago = datetime.now(UTC) - timedelta(days=7)
    counts = select(
        func.count().label("total"),
        func.count().filter(~Registration.is_active).label("blocked"),
        func.count().filter(Registration.created_at > week_ago).label("new"),
    )
    admin_counts, user_counts = admins.execute(counts).one(), users.execute(counts).one()
    requests = users.execute(
        select(
            func.count().filter(SupportRequest.status == "Open").label("open_requests"),
            func.count()
            .filter(SupportRequest.status == "In progress")
            .label("requests_in_progress"),
        )
    ).one()
    departments: Counter[str] = Counter()
    by_department = select(Registration.department, func.count()).group_by(Registration.department)
    for db in (admins, users):
        for department, people in db.execute(by_department):
            departments[department] += people
    return {
        "end_users": user_counts.total,
        "super_admins": admin_counts.total,
        "blocked": user_counts.blocked + admin_counts.blocked,
        "new_this_week": user_counts.new + admin_counts.new,
        **requests._mapping,
        "departments": [
            {"department": department, "people": people}
            for department, people in sorted(departments.items(), key=lambda d: (-d[1], d[0]))
        ],
    }


@router.get("/registrations", response_model=Page[RegistrationRead])
def list_registrations(
    admins: AdminDb,
    users: UsersDb,
    role: Literal["user", "admin"] = "user",
    search: Annotated[str, Query(max_length=150)] = "",
    page: PageNumber = 1,
):
    query = select(Registration).order_by(Registration.id.desc())
    # PostgreSQL text cannot contain a null character.
    if search := search.replace("\0", "").strip():
        columns = (
            Registration.full_name,
            Registration.email,
            Registration.phone,
            Registration.department,
        )
        query = query.where(or_(*(c.icontains(search, autoescape=True) for c in columns)))
    return list_page(admins if role == "admin" else users, query, page)


@router.get("/registrations/{registration_id}", response_model=RegistrationRead)
def view_registration(registration: Found):
    return registration


@router.put("/registrations/{registration_id}", response_model=RegistrationRead)
def edit_registration(
    registration: Found,
    data: RegistrationDetails,
    admins: AdminDb,
    users: UsersDb,
    admin: SuperAdmin,
):
    own = database_of(registration)
    changed = {
        name: value
        for name, value in data.model_dump().items()
        if value != getattr(registration, name)
    }
    if not changed:
        return registration
    record(admins, admin, f"Edited {registration.email}: {', '.join(changed).replace('_', ' ')}")
    if "email" in changed:
        # A reset link sent to the old address must not open the account any more.
        own.execute(
            delete(PasswordReset).where(PasswordReset.registration_id == registration.id)
        )
    for name, value in changed.items():
        setattr(registration, name, value)
    try:
        own.flush()
        # The unique constraint covers one database, so the other one is checked here.
        taken = "email" in changed and find_by_email(data.email, users if own is admins else admins)
    except IntegrityError:
        taken = True
    if taken:
        users.rollback()
        admins.rollback()
        return email_taken()
    save(users, admins)
    return registration


@router.put("/registrations/{registration_id}/access", response_model=RegistrationRead)
def change_access(
    registration: Found, data: Access, admins: AdminDb, users: UsersDb, admin: SuperAdmin
):
    # This also means there is always at least one working super admin.
    if registration.id == admin.id:
        return failure(400, "You cannot change your own access.")
    if data.is_active != registration.is_active:
        action = "Unblocked" if data.is_active else "Blocked"
        record(admins, admin, f"{action} {registration.email}")
        registration.is_active = data.is_active
    if not data.is_active:
        for table in (LoginSession, PasswordReset):
            database_of(registration).execute(
                delete(table).where(table.registration_id == registration.id)
            )
    if data.is_admin != registration.is_admin:
        role = "a super admin" if data.is_admin else "an end user"
        record(admins, admin, f"Made {registration.email} {role}")
        return move(registration, admins if data.is_admin else users, data.is_admin)
    save(users, admins)
    return registration


@router.get("/activity", response_model=Page[ActivityRead])
def list_activity(admins: AdminDb, page: PageNumber = 1):
    return list_page(admins, select(Activity).order_by(Activity.id.desc()), page)
