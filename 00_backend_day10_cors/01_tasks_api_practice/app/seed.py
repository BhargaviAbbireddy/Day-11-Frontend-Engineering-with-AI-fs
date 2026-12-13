"""Idempotent synthetic seed helper for Day 11 Tasks Practice API."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Category, Task

SAMPLE_CATEGORIES = [
    {"name": "Frontend", "description": "React 19, Vite, and TypeScript UI components"},
    {"name": "Backend", "description": "FastAPI endpoints and CORS middleware"},
    {"name": "Accessibility", "description": "WCAG labels, focus, and Lighthouse checks"},
]

SAMPLE_TASKS = [
    {
        "title": "Enable CORSMiddleware for http://localhost:5173",
        "description": "Allow Vite dev server to call FastAPI /tasks and /tickets",
        "completed": True,
        "priority": "high",
        "due_date": date(2026, 12, 18),
        "category": "Backend",
    },
    {
        "title": "Review TaskCard accessibility labels and contrast",
        "description": "Add htmlFor labels, focus-visible ring, and WCAG AA contrast",
        "completed": False,
        "priority": "high",
        "due_date": date(2026, 12, 19),
        "category": "Accessibility",
    },
    {
        "title": "Verify loading, empty, and error states",
        "description": "Simulate API down and ensure retry banner displays cleanly",
        "completed": False,
        "priority": "medium",
        "due_date": date(2026, 12, 20),
        "category": "Frontend",
    },
]


def seed_tasks(db: Session) -> dict[str, int]:
    categories_by_name: dict[str, Category] = {}
    cats_created = 0
    for cat_data in SAMPLE_CATEGORIES:
        existing = db.scalar(select(Category).where(Category.name == cat_data["name"]))
        if existing is None:
            cat = Category(**cat_data)
            db.add(cat)
            db.flush()
            categories_by_name[cat.name] = cat
            cats_created += 1
        else:
            categories_by_name[existing.name] = existing

    tasks_created = 0
    for task_data in SAMPLE_TASKS:
        existing_task = db.scalar(select(Task).where(Task.title == task_data["title"]))
        if existing_task is not None:
            continue
        cat = categories_by_name.get(str(task_data["category"]))
        db.add(
            Task(
                title=str(task_data["title"]),
                description=str(task_data["description"]),
                completed=bool(task_data["completed"]),
                priority=str(task_data["priority"]),
                due_date=task_data["due_date"],  # type: ignore[arg-type]
                category_id=cat.id if cat else None,
            )
        )
        tasks_created += 1

    db.commit()
    return {"categories_created": cats_created, "tasks_created": tasks_created}


if __name__ == "__main__":
    with SessionLocal() as session:
        summary = seed_tasks(session)
    print(f"Tasks seed complete: {summary}")
