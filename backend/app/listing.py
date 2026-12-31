from typing import Annotated

from fastapi import Path, Query
from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

PAGE_SIZE = 20
PageNumber = Annotated[int, Query(ge=1, le=1_000_000)]
RecordId = Annotated[int, Path(ge=1, le=2**31 - 1)]


def list_page(session: Session, query: Select, page: int) -> dict:
    """One page of an ordered query, with the total for the page links."""
    total = session.scalar(select(func.count()).select_from(query.order_by(None).subquery()))
    items = session.scalars(query.limit(PAGE_SIZE).offset((page - 1) * PAGE_SIZE)).all()
    return {"items": items, "total": total, "page": page, "page_size": PAGE_SIZE}
