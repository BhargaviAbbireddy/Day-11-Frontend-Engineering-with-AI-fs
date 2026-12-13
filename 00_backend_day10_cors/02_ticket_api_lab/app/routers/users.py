"""Users REST endpoints."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions import ConflictProblemError
from app.models import User
from app.pagination import paginate_scalars
from app.queries import get_user_or_404
from app.schemas import PaginatedUsersResponse, ProblemDetail, UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=PaginatedUsersResponse)
def list_users(
    page: int = Query(default=1, ge=1, description="1-based page number"),
    page_size: int = Query(default=10, ge=1, le=100, description="Items per page (1-100)"),
    db: Session = Depends(get_db),
) -> dict:
    stmt = select(User).order_by(User.id.asc())
    return paginate_scalars(db, stmt, page=page, page_size=page_size)


@router.get(
    "/{user_id}",
    response_model=UserRead,
    responses={404: {"model": ProblemDetail}},
)
def get_user(user_id: int, db: Session = Depends(get_db)) -> User:
    return get_user_or_404(db, user_id)


@router.post(
    "",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"model": ProblemDetail}, 422: {"model": ProblemDetail}},
)
def create_user(payload: UserCreate, db: Session = Depends(get_db)) -> User:
    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing is not None:
        raise ConflictProblemError(
            title="Duplicate Email",
            detail=f"A user with email '{payload.email}' already exists.",
            slug="duplicate-email",
        )

    user = User(name=payload.name, email=payload.email, role=payload.role.value)
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictProblemError(
            title="Duplicate Email",
            detail=f"A user with email '{payload.email}' already exists.",
            slug="duplicate-email",
        ) from exc
    db.refresh(user)
    return user
