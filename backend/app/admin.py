from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, func, or_, select
from sqlalchemy.exc import IntegrityError

from .activity import record
from .auth import Db, SuperAdmin, super_admin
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


def find(session: Db, registration_id: RecordId) -> Registration:
    registration = session.get(Registration, registration_id)
    if not registration:
        raise HTTPException(404, "This registration does not exist.")
    return registration


Found = Annotated[Registration, Depends(find)]


@router.get("/summary", response_model=Summary)
def summary(session: Db):
    week_ago = datetime.now(UTC) - timedelta(days=7)
    people = session.execute(
        select(
            func.count().filter(~Registration.is_admin).label("end_users"),
            func.count().filter(Registration.is_admin).label("super_admins"),
            func.count().filter(~Registration.is_active).label("blocked"),
            func.count().filter(Registration.created_at > week_ago).label("new_this_week"),
        )
    ).one()
    requests = session.execute(
        select(
            func.count().filter(SupportRequest.status == "Open").label("open_requests"),
            func.count()
            .filter(SupportRequest.status == "In progress")
            .label("requests_in_progress"),
        )
    ).one()
    departments = session.execute(
        select(Registration.department, func.count().label("people"))
        .group_by(Registration.department)
        .order_by(func.count().desc(), Registration.department)
    ).mappings()
    return {**people._mapping, **requests._mapping, "departments": departments.all()}


@router.get("/registrations", response_model=Page[RegistrationRead])
def list_registrations(
    session: Db, search: Annotated[str, Query(max_length=150)] = "", page: PageNumber = 1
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
    return list_page(session, query, page)


@router.get("/registrations/{registration_id}", response_model=RegistrationRead)
def view_registration(registration: Found):
    return registration


@router.put("/registrations/{registration_id}", response_model=RegistrationRead)
def edit_registration(
    registration: Found, data: RegistrationDetails, session: Db, admin: SuperAdmin
):
    changed = {
        name: value
        for name, value in data.model_dump().items()
        if value != getattr(registration, name)
    }
    if not changed:
        return registration
    record(session, admin, f"Edited {registration.email}: {', '.join(changed).replace('_', ' ')}")
    if "email" in changed:
        # A reset link sent to the old address must not open the account any more.
        session.execute(
            delete(PasswordReset).where(PasswordReset.registration_id == registration.id)
        )
    for name, value in changed.items():
        setattr(registration, name, value)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        return email_taken()
    return registration


@router.put("/registrations/{registration_id}/access", response_model=RegistrationRead)
def change_access(registration: Found, data: Access, session: Db, admin: SuperAdmin):
    # This also means there is always at least one working super admin.
    if registration.id == admin.id:
        return failure(400, "You cannot change your own access.")
    if data.is_active != registration.is_active:
        record(session, admin, f"{'Unblocked' if data.is_active else 'Blocked'} {registration.email}")
    if data.is_admin != registration.is_admin:
        role = "a super admin" if data.is_admin else "an end user"
        record(session, admin, f"Made {registration.email} {role}")
    registration.is_active, registration.is_admin = data.is_active, data.is_admin
    if not data.is_active:
        for table in (LoginSession, PasswordReset):
            session.execute(delete(table).where(table.registration_id == registration.id))
    session.commit()
    return registration


@router.get("/activity", response_model=Page[ActivityRead])
def list_activity(session: Db, page: PageNumber = 1):
    return list_page(session, select(Activity).order_by(Activity.id.desc()), page)
