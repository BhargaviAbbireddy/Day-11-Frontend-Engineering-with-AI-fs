"""FastAPI application for Day 10 Practice Activities (Rows 102-105)."""

import os

from fastapi import Depends, FastAPI, Query, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.exceptions import (
    CategoryNotFoundError,
    DuplicateCategoryError,
    TaskNotFoundError,
    register_exception_handlers,
)
from app.models import Category, Task
from app.schemas import (
    CategoryCreate,
    CategoryRead,
    Priority,
    ProblemDetail,
    TaskCreate,
    TaskPatch,
    TaskRead,
    TaskUpdate,
)

app = FastAPI(
    title="Tasks Practice API (Day 10)",
    version="1.0.0",
    description=(
        "Day 10 progressive practice API covering CRUD, Pydantic validation, "
        "SQLAlchemy 2.0 2-table joins, Alembic migrations (due_date), "
        "HTTP method semantics (201/204/PATCH), and RFC 9457 Problem Details."
    ),
)

DEFAULT_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]


def _allowed_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "")
    if not raw.strip():
        return DEFAULT_CORS_ORIGINS
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)


def _get_category_or_404(db: Session, category_id: int) -> Category:
    category = db.get(Category, category_id)
    if category is None:
        raise CategoryNotFoundError(category_id)
    return category


def _get_task_or_404(db: Session, task_id: int) -> Task:
    stmt = (
        select(Task)
        .options(joinedload(Task.category))
        .where(Task.id == task_id)
    )
    task = db.scalars(stmt).unique().one_or_none()
    if task is None:
        raise TaskNotFoundError(task_id)
    return task


@app.get("/health", tags=["Health"])
def health(db: Session = Depends(get_db)) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@app.get("/categories", response_model=list[CategoryRead], tags=["Categories"])
def list_categories(db: Session = Depends(get_db)) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.id.asc())).all())


@app.post(
    "/categories",
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Categories"],
    responses={409: {"model": ProblemDetail}, 422: {"model": ProblemDetail}},
)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)) -> Category:
    existing = db.scalar(select(Category).where(Category.name == payload.name))
    if existing is not None:
        raise DuplicateCategoryError(payload.name)

    category = Category(name=payload.name, description=payload.description)
    db.add(category)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise DuplicateCategoryError(payload.name) from exc
    db.refresh(category)
    return category


@app.get(
    "/categories/{category_id}",
    response_model=CategoryRead,
    tags=["Categories"],
    responses={404: {"model": ProblemDetail}},
)
def get_category(category_id: int, db: Session = Depends(get_db)) -> Category:
    return _get_category_or_404(db, category_id)


@app.get(
    "/tasks",
    response_model=list[TaskRead],
    tags=["Tasks"],
    responses={422: {"model": ProblemDetail}},
)
def list_tasks(
    completed: bool | None = Query(default=None),
    priority: Priority | None = Query(default=None),
    category_id: int | None = Query(default=None, ge=1),
    category_name: str | None = Query(default=None, min_length=1),
    db: Session = Depends(get_db),
) -> list[Task]:
    stmt = (
        select(Task)
        .options(joinedload(Task.category))
        .order_by(Task.id.asc())
    )
    if completed is not None:
        stmt = stmt.where(Task.completed == completed)
    if priority is not None:
        stmt = stmt.where(Task.priority == priority.value)
    if category_id is not None:
        stmt = stmt.where(Task.category_id == category_id)
    if category_name is not None:
        stmt = stmt.join(Task.category).where(Category.name == category_name.strip())

    return list(db.scalars(stmt).unique().all())


@app.get(
    "/tasks/{task_id}",
    response_model=TaskRead,
    tags=["Tasks"],
    responses={404: {"model": ProblemDetail}},
)
def get_task(task_id: int, db: Session = Depends(get_db)) -> Task:
    return _get_task_or_404(db, task_id)


@app.post(
    "/tasks",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Tasks"],
    responses={404: {"model": ProblemDetail}, 422: {"model": ProblemDetail}},
)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)) -> Task:
    if payload.category_id is not None:
        _get_category_or_404(db, payload.category_id)

    task = Task(
        title=payload.title,
        description=payload.description,
        completed=payload.completed,
        priority=payload.priority.value,
        due_date=payload.due_date,
        category_id=payload.category_id,
    )
    db.add(task)
    db.commit()
    return _get_task_or_404(db, task.id)


@app.put(
    "/tasks/{task_id}",
    response_model=TaskRead,
    tags=["Tasks"],
    responses={404: {"model": ProblemDetail}, 422: {"model": ProblemDetail}},
)
def replace_task(
    task_id: int,
    payload: TaskUpdate,
    db: Session = Depends(get_db),
) -> Task:
    task = _get_task_or_404(db, task_id)
    if payload.category_id is not None:
        _get_category_or_404(db, payload.category_id)

    task.title = payload.title
    task.description = payload.description
    task.completed = payload.completed
    task.priority = payload.priority.value
    task.due_date = payload.due_date
    task.category_id = payload.category_id
    db.commit()
    return _get_task_or_404(db, task.id)


@app.patch(
    "/tasks/{task_id}",
    response_model=TaskRead,
    tags=["Tasks"],
    responses={404: {"model": ProblemDetail}, 422: {"model": ProblemDetail}},
)
def patch_task(
    task_id: int,
    payload: TaskPatch,
    db: Session = Depends(get_db),
) -> Task:
    task = _get_task_or_404(db, task_id)
    updates = payload.model_dump(exclude_unset=True)
    if "category_id" in updates and updates["category_id"] is not None:
        _get_category_or_404(db, updates["category_id"])
    if "priority" in updates and updates["priority"] is not None:
        updates["priority"] = Priority(updates["priority"]).value

    for field, value in updates.items():
        setattr(task, field, value)

    db.commit()
    return _get_task_or_404(db, task.id)


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Tasks"],
    responses={404: {"model": ProblemDetail}},
)
def delete_task(task_id: int, db: Session = Depends(get_db)) -> None:
    task = _get_task_or_404(db, task_id)
    db.delete(task)
    db.commit()
