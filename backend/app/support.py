from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from .activity import record
from .auth import Db, EndUser, SuperAdmin, super_admin
from .listing import PageNumber, RecordId, list_page
from .models import SupportRequest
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
def my_requests(session: Db, user: EndUser, page: PageNumber = 1):
    query = select(SupportRequest).where(SupportRequest.registration_id == user.id)
    return list_page(session, query.order_by(SupportRequest.id.desc()), page)


@router.post("/api/requests", response_model=SupportRequestRead, status_code=201)
def create_request(data: SupportRequestCreate, session: Db, user: EndUser):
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


def find(session: Db, request_id: RecordId) -> SupportRequest:
    request = session.get(SupportRequest, request_id)
    if not request:
        raise HTTPException(404, "This request does not exist.")
    return request


Found = Annotated[SupportRequest, Depends(find)]


@admin_router.get("", response_model=Page[SupportRequestAdminRead])
def list_requests(session: Db, status: RequestStatus | None = None, page: PageNumber = 1):
    query = select(SupportRequest).options(joinedload(SupportRequest.person))
    if status:
        query = query.where(SupportRequest.status == status)
    return list_page(session, query.order_by(SupportRequest.id.desc()), page)


@admin_router.get("/{request_id}", response_model=SupportRequestAdminRead)
def view_request(request: Found):
    return request


@admin_router.put("/{request_id}", response_model=SupportRequestAdminRead)
def update_request(request: Found, data: SupportRequestUpdate, session: Db, admin: SuperAdmin):
    reply = data.reply.replace("\0", "").strip() or None
    if (data.status, reply) != (request.status, request.reply):
        record(session, admin, f"Updated request #{request.id} ({data.status}): {request.subject}")
        request.status, request.reply = data.status, reply
        request.updated_at = datetime.now(UTC)
        session.commit()
    return request


router.include_router(admin_router)
