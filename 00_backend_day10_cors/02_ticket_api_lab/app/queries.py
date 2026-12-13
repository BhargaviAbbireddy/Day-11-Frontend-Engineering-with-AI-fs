"""Shared database query helpers for Support Ticket API routers."""

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.exceptions import ResourceNotFoundError
from app.models import Comment, Ticket, User


def get_user_or_404(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise ResourceNotFoundError("User", user_id)
    return user


def get_ticket_or_404(db: Session, ticket_id: int, *, include_comments: bool = False) -> Ticket:
    stmt = (
        select(Ticket)
        .options(
            joinedload(Ticket.reporter),
            joinedload(Ticket.assignee),
        )
        .where(Ticket.id == ticket_id)
    )
    if include_comments:
        stmt = stmt.options(joinedload(Ticket.comments).joinedload(Comment.author))

    ticket = db.scalars(stmt).unique().one_or_none()
    if ticket is None:
        raise ResourceNotFoundError("Ticket", ticket_id)
    return ticket
