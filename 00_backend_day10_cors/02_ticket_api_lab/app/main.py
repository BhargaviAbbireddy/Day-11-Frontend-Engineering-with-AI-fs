"""FastAPI application entrypoint for the Day 10 Support Ticket API Lab."""

import os

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions import register_exception_handlers
from app.routers import comments, tickets, users
from app.schemas import HealthResponse

app = FastAPI(
    title="Support Ticket API",
    version="1.0.0",
    description=(
        "Day 10 Lab (FS02): OpenAPI-first persistent Ticket API built with FastAPI, "
        "SQLAlchemy 2.0, Alembic migrations, pagination, filtering, and RFC 9457 Problem Details."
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


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check(db: Session = Depends(get_db)) -> HealthResponse:
    """Verify application and database connectivity."""
    db.execute(text("SELECT 1"))
    return HealthResponse(status="ok", database="connected")


app.include_router(users.router)
app.include_router(tickets.router)
app.include_router(comments.router)
