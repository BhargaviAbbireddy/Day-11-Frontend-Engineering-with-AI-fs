"""Ticket comments REST endpoints."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Comment
from app.pagination import paginate_scalars
from app.queries import get_ticket_or_404, get_user_or_404
from app.schemas import CommentCreate, CommentRead, PaginatedCommentsResponse, ProblemDetail

router = APIRouter(prefix="/tickets/{ticket_id}/comments", tags=["Comments"])


@router.get(
    "",
    response_model=PaginatedCommentsResponse,
    responses={404: {"model": ProblemDetail}},
)
def list_comments(
    ticket_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
) -> dict:
    get_ticket_or_404(db, ticket_id)
    stmt = (
        select(Comment)
        .options(joinedload(Comment.author))
        .where(Comment.ticket_id == ticket_id)
        .order_by(Comment.created_at.asc(), Comment.id.asc())
    )
    return paginate_scalars(db, stmt, page=page, page_size=page_size)


@router.post(
    "",
    response_model=CommentRead,
    status_code=status.HTTP_201_CREATED,
    responses={404: {"model": ProblemDetail}, 422: {"model": ProblemDetail}},
)
def add_comment(
    ticket_id: int,
    payload: CommentCreate,
    db: Session = Depends(get_db),
) -> Comment:
    get_ticket_or_404(db, ticket_id)
    get_user_or_404(db, payload.author_id)

    comment = Comment(
        ticket_id=ticket_id,
        author_id=payload.author_id,
        body=payload.body,
    )
    db.add(comment)
    db.commit()
    stmt = (
        select(Comment)
        .options(joinedload(Comment.author))
        .where(Comment.id == comment.id)
    )
    return db.scalars(stmt).one()
