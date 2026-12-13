"""Reusable offset/limit pagination helper for SQLAlchemy 2.0 queries."""

import math
from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session


def paginate_scalars(
    db: Session,
    stmt: Select[Any],
    *,
    page: int,
    page_size: int,
) -> dict[str, Any]:
    """Execute a filtered SQLAlchemy select statement and return paginated items + metadata."""
    count_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
    total = int(db.scalar(count_stmt) or 0)
    total_pages = max(1, math.ceil(total / page_size)) if total > 0 else 0
    offset = (page - 1) * page_size
    items = list(db.scalars(stmt.offset(offset).limit(page_size)).unique().all())
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1 and total > 0,
    }
