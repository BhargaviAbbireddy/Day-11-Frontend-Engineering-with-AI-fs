"""Pydantic v2 schemas for Day 10 Tasks Practice API."""

from datetime import date, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Priority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ProblemDetail(BaseModel):
    """RFC 9457 Problem Details error response."""

    type: str
    title: str
    status: int
    detail: str
    instance: str
    errors: list[dict[str, Any]] | None = None


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=80)
    description: str | None = Field(default=None, max_length=255)

    @field_validator("name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 2:
            raise ValueError("Category name must be at least 2 characters.")
        return cleaned


class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    created_at: datetime


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    completed: bool = False
    priority: Priority = Priority.MEDIUM
    due_date: date | None = None
    category_id: int | None = Field(default=None, ge=1)

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Title cannot be blank.")
        return cleaned


class TaskUpdate(BaseModel):
    """Full PUT replacement payload (idempotent)."""

    title: str = Field(..., min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    completed: bool
    priority: Priority
    due_date: date | None = None
    category_id: int | None = Field(default=None, ge=1)


class TaskPatch(BaseModel):
    """Partial PATCH update payload."""

    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    completed: bool | None = None
    priority: Priority | None = None
    due_date: date | None = None
    category_id: int | None = Field(default=None, ge=1)


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    completed: bool
    priority: Priority
    due_date: date | None
    category_id: int | None
    category: CategoryRead | None = None
    created_at: datetime
    updated_at: datetime
