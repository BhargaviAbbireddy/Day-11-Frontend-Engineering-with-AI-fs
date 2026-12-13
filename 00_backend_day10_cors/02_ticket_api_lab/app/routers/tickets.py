"""Tickets REST endpoints with filtering, pagination, and transition checks."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.exceptions import ConflictProblemError
from app.models import ALLOWED_STATUS_TRANSITIONS, Ticket, TicketPriority, TicketStatus
from app.pagination import paginate_scalars
from app.queries import get_ticket_or_404, get_user_or_404
from app.schemas import (
    PaginatedTicketsResponse,
    ProblemDetail,
    TicketCreate,
    TicketDetailRead,
    TicketPatch,
    TicketRead,
    TicketReplace,
)

router = APIRouter(prefix="/tickets", tags=["Tickets"])


def _validate_transition(current: str, target: TicketStatus) -> None:
    current_enum = TicketStatus(current)
    allowed = ALLOWED_STATUS_TRANSITIONS[current_enum]
    if target not in allowed:
        allowed_values = ", ".join(sorted(item.value for item in allowed))
        raise ConflictProblemError(
            title="Invalid Status Transition",
            detail=(
                f"Cannot transition ticket from '{current_enum.value}' to '{target.value}'. "
                f"Allowed targets: {allowed_values}."
            ),
            slug="invalid-status-transition",
        )


def _apply_ticket_updates(ticket: Ticket, updates: dict, db: Session) -> Ticket:
    if "assignee_id" in updates and updates["assignee_id"] is not None:
        get_user_or_404(db, updates["assignee_id"])
    if "status" in updates and updates["status"] is not None:
        target_status = TicketStatus(updates["status"])
        _validate_transition(ticket.status, target_status)
        updates["status"] = target_status.value
    if "priority" in updates and updates["priority"] is not None:
        updates["priority"] = TicketPriority(updates["priority"]).value

    for field, value in updates.items():
        setattr(ticket, field, value)

    db.commit()
    return get_ticket_or_404(db, ticket.id)


@router.get(
    "",
    response_model=PaginatedTicketsResponse,
    responses={422: {"model": ProblemDetail}},
)
def list_tickets(
    status_filter: TicketStatus | None = Query(default=None, alias="status"),
    priority: TicketPriority | None = Query(default=None),
    category: str | None = Query(default=None, min_length=1, max_length=60),
    reporter_id: int | None = Query(default=None, ge=1),
    assignee_id: int | None = Query(default=None, ge=1),
    search: str | None = Query(default=None, min_length=1, max_length=120),
    page: int = Query(default=1, ge=1, description="1-based page number"),
    page_size: int = Query(default=10, ge=1, le=100, description="Items per page (1-100)"),
    db: Session = Depends(get_db),
) -> dict:
    stmt = (
        select(Ticket)
        .options(joinedload(Ticket.reporter), joinedload(Ticket.assignee))
        .order_by(Ticket.id.desc())
    )
    if status_filter is not None:
        stmt = stmt.where(Ticket.status == status_filter.value)
    if priority is not None:
        stmt = stmt.where(Ticket.priority == priority.value)
    if category is not None:
        stmt = stmt.where(Ticket.category == category.strip())
    if reporter_id is not None:
        stmt = stmt.where(Ticket.reporter_id == reporter_id)
    if assignee_id is not None:
        stmt = stmt.where(Ticket.assignee_id == assignee_id)
    if search is not None:
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(Ticket.title.ilike(pattern), Ticket.description.ilike(pattern))
        )

    return paginate_scalars(db, stmt, page=page, page_size=page_size)


@router.get(
    "/{ticket_id}",
    response_model=TicketDetailRead,
    responses={404: {"model": ProblemDetail}},
)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)) -> Ticket:
    return get_ticket_or_404(db, ticket_id, include_comments=True)


@router.post(
    "",
    response_model=TicketRead,
    status_code=status.HTTP_201_CREATED,
    responses={404: {"model": ProblemDetail}, 422: {"model": ProblemDetail}},
)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db)) -> Ticket:
    get_user_or_404(db, payload.reporter_id)
    if payload.assignee_id is not None:
        get_user_or_404(db, payload.assignee_id)

    ticket = Ticket(
        title=payload.title,
        description=payload.description,
        category=payload.category,
        priority=payload.priority.value,
        status=TicketStatus.OPEN.value,
        reporter_id=payload.reporter_id,
        assignee_id=payload.assignee_id,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return get_ticket_or_404(db, ticket.id)


@router.put(
    "/{ticket_id}",
    response_model=TicketRead,
    responses={
        404: {"model": ProblemDetail},
        409: {"model": ProblemDetail},
        422: {"model": ProblemDetail},
    },
)
def replace_ticket(
    ticket_id: int,
    payload: TicketReplace,
    db: Session = Depends(get_db),
) -> Ticket:
    ticket = get_ticket_or_404(db, ticket_id)
    updates = payload.model_dump()
    return _apply_ticket_updates(ticket, updates, db)


@router.patch(
    "/{ticket_id}",
    response_model=TicketRead,
    responses={
        404: {"model": ProblemDetail},
        409: {"model": ProblemDetail},
        422: {"model": ProblemDetail},
    },
)
def patch_ticket(
    ticket_id: int,
    payload: TicketPatch,
    db: Session = Depends(get_db),
) -> Ticket:
    ticket = get_ticket_or_404(db, ticket_id)
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return ticket
    return _apply_ticket_updates(ticket, updates, db)


@router.delete(
    "/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": ProblemDetail}},
)
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)) -> None:
    ticket = get_ticket_or_404(db, ticket_id)
    db.delete(ticket)
    db.commit()
