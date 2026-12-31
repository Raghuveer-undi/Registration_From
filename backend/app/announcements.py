from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from .activity import record
from .auth import Db, SuperAdmin, current_user
from .listing import PageNumber, RecordId, list_page
from .models import Announcement
from .schemas import AnnouncementCreate, AnnouncementRead, Page

# Everyone signed in can read announcements; only super admins can change them.
router = APIRouter(prefix="/api/announcements", dependencies=[Depends(current_user)])


@router.get("", response_model=Page[AnnouncementRead])
def list_announcements(session: Db, page: PageNumber = 1):
    return list_page(session, select(Announcement).order_by(Announcement.id.desc()), page)


@router.post("", response_model=AnnouncementRead, status_code=201)
def publish_announcement(data: AnnouncementCreate, session: Db, admin: SuperAdmin):
    announcement = Announcement(**data.model_dump())
    session.add(announcement)
    record(session, admin, f"Published announcement: {data.title}")
    session.commit()
    return announcement


@router.delete("/{announcement_id}", status_code=204)
def delete_announcement(announcement_id: RecordId, session: Db, admin: SuperAdmin):
    announcement = session.get(Announcement, announcement_id)
    if not announcement:
        raise HTTPException(404, "This announcement does not exist.")
    record(session, admin, f"Deleted announcement: {announcement.title}")
    session.delete(announcement)
    session.commit()
