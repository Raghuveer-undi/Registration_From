from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select

from .accounts import save
from .activity import record
from .auth import EndUser, SuperAdmin, super_admin
from .database import AdminDb, UsersDb
from .listing import PageNumber, RecordId, list_page
from .models import Registration, SupportRequest
from .responses import failure
from .schemas import (
    Page,
    RequestStatus,
    SupportRequestAdminRead,
    SupportRequestCreate,
    SupportRequestRead,
    SupportRequestUpdate,
)

MAX_UNRESOLVED = 20

router = APIRouter()


@router.get("/api/requests", response_model=Page[SupportRequestRead])
def my_requests(session: UsersDb, user: EndUser, page: PageNumber = 1):
    query = select(SupportRequest).where(SupportRequest.registration_id == user.id)
    return list_page(session, query.order_by(SupportRequest.id.desc()), page)


@router.post("/api/requests", response_model=SupportRequestRead, status_code=201)
def create_request(data: SupportRequestCreate, session: UsersDb, user: EndUser):
    unresolved = session.scalar(
        select(func.count()).where(
            SupportRequest.registration_id == user.id, SupportRequest.status != "Resolved"
        )
    )
    if unresolved >= MAX_UNRESOLVED:
        return failure(409, f"You already have {MAX_UNRESOLVED} unresolved requests.")
    request = SupportRequest(registration_id=user.id, **data.model_dump())
    session.add(request)
    session.commit()
    return request


admin_router = APIRouter(prefix="/api/admin/requests", dependencies=[Depends(super_admin)])


def add_people(requests: list[SupportRequest], admins: AdminDb, users: UsersDb) -> None:
    """Sets the sender of each request. They may have become a super admin since."""
    ids = {request.registration_id for request in requests}
    query = select(Registration).where(Registration.id.in_(ids))
    people = {person.id: person for db in (users, admins) for person in db.scalars(query)}
    for request in requests:
        number = request.registration_id
        request.person = people.get(number) or Registration(
            id=number, full_name="Deleted account", email="", phone="", department=""
        )


def find(admins: AdminDb, users: UsersDb, request_id: RecordId) -> SupportRequest:
    request = users.get(SupportRequest, request_id)
    if not request:
        raise HTTPException(404, "This request does not exist.")
    add_people([request], admins, users)
    return request


Found = Annotated[SupportRequest, Depends(find)]


@admin_router.get("", response_model=Page[SupportRequestAdminRead])
def list_requests(
    admins: AdminDb, users: UsersDb, status: RequestStatus | None = None, page: PageNumber = 1
):
    query = select(SupportRequest)
    if status:
        query = query.where(SupportRequest.status == status)
    found = list_page(users, query.order_by(SupportRequest.id.desc()), page)
    add_people(found["items"], admins, users)
    return found


@admin_router.get("/{request_id}", response_model=SupportRequestAdminRead)
def view_request(request: Found):
    return request


@admin_router.put("/{request_id}", response_model=SupportRequestAdminRead)
def update_request(
    request: Found, data: SupportRequestUpdate, admins: AdminDb, users: UsersDb, admin: SuperAdmin
):
    reply = data.reply.replace("\0", "").strip() or None
    if (data.status, reply) != (request.status, request.reply):
        record(admins, admin, f"Updated request #{request.id} ({data.status}): {request.subject}")
        request.status, request.reply = data.status, reply
        request.updated_at = datetime.now(UTC)
        save(users, admins)
    return request


router.include_router(admin_router)
