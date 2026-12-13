"""Row 102 Reference Snapshot: In-Memory FastAPI /tasks CRUD API.

Run standalone for Step 1 comparison:
    uv run uvicorn reference_in_memory_v1:app --reload --port 8002
"""

from enum import StrEnum
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field


class Priority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    completed: bool = False
    priority: Priority = Priority.MEDIUM


class TaskUpdate(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    completed: bool
    priority: Priority


class TaskOut(BaseModel):
    id: int
    title: str
    description: str | None
    completed: bool
    priority: Priority


app = FastAPI(
    title="Tasks API (Row 102 In-Memory Snapshot)",
    version="0.1.0",
    description="Initial in-memory CRUD API before SQLAlchemy + Alembic persistence.",
)

_tasks: dict[int, dict] = {
    1: {
        "id": 1,
        "title": "Set up uv FastAPI project",
        "description": "Initialize project and test /docs",
        "completed": True,
        "priority": Priority.HIGH,
    }
}
_next_id = 2


@app.get("/tasks", response_model=list[TaskOut])
def list_tasks() -> list[dict]:
    return list(_tasks.values())


@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int) -> dict:
    task = _tasks.get(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found",
        )
    return task


@app.post("/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate) -> dict:
    global _next_id
    task = {"id": _next_id, **payload.model_dump()}
    _tasks[_next_id] = task
    _next_id += 1
    return task


@app.put("/tasks/{task_id}", response_model=TaskOut)
def replace_task(task_id: int, payload: TaskUpdate) -> dict:
    if task_id not in _tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found",
        )
    updated = {"id": task_id, **payload.model_dump()}
    _tasks[task_id] = updated
    return updated


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> None:
    if task_id not in _tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found",
        )
    del _tasks[task_id]
