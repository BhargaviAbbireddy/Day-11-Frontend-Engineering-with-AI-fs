"""Pydantic v2 request and response schemas for Support Ticket API."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import TicketPriority, TicketStatus, UserRole


class ProblemDetail(BaseModel):
    """RFC 9457 Problem Details error response."""

    type: str
    title: str
    status: int
    detail: str
    instance: str
    errors: list[dict[str, Any]] | None = None


class HealthResponse(BaseModel):
    status: str
    database: str


class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=160)
    role: UserRole = UserRole.EMPLOYEE

    @field_validator("name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 2:
            raise ValueError("Name must contain at least 2 non-whitespace characters.")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, v: str) -> str:
        cleaned = v.strip().lower()
        if "@" not in cleaned or "." not in cleaned.split("@")[-1]:
            raise ValueError("Must be a valid email address.")
        return cleaned


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: UserRole
    created_at: datetime


class PaginatedUsersResponse(BaseModel):
    items: list[UserRead]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


class CommentCreate(BaseModel):
    author_id: int = Field(..., ge=1)
    body: str = Field(..., min_length=1, max_length=2000)

    @field_validator("body")
    @classmethod
    def strip_body(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Comment body cannot be blank.")
        return cleaned


class CommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    author_id: int
    body: str
    created_at: datetime
    author: UserRead | None = None


class PaginatedCommentsResponse(BaseModel):
    items: list[CommentRead]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


class TicketCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=150)
    description: str = Field(..., min_length=5, max_length=4000)
    category: str = Field(..., min_length=2, max_length=60)
    priority: TicketPriority = TicketPriority.MEDIUM
    reporter_id: int = Field(..., ge=1)
    assignee_id: int | None = Field(default=None, ge=1)

    @field_validator("title", "description", "category")
    @classmethod
    def strip_non_empty(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank.")
        return cleaned


class TicketReplace(BaseModel):
    """Full replacement payload for PUT /tickets/{ticket_id}."""

    title: str = Field(..., min_length=3, max_length=150)
    description: str = Field(..., min_length=5, max_length=4000)
    category: str = Field(..., min_length=2, max_length=60)
    status: TicketStatus
    priority: TicketPriority
    assignee_id: int | None = Field(default=None, ge=1)


class TicketPatch(BaseModel):
    """Partial update payload for PATCH /tickets/{ticket_id}."""

    title: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = Field(default=None, min_length=5, max_length=4000)
    category: str | None = Field(default=None, min_length=2, max_length=60)
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assignee_id: int | None = Field(default=None, ge=1)


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    category: str
    status: TicketStatus
    priority: TicketPriority
    reporter_id: int
    assignee_id: int | None
    created_at: datetime
    updated_at: datetime
    reporter: UserRead | None = None
    assignee: UserRead | None = None


class TicketDetailRead(TicketRead):
    comments: list[CommentRead] = []


class PaginatedTicketsResponse(BaseModel):
    items: list[TicketRead]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool
