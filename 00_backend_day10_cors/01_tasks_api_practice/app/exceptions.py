"""Custom domain exceptions and RFC 7807 / RFC 9457 Problem Details handlers."""

from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

PROBLEM_MEDIA_TYPE = "application/problem+json"


class TaskNotFoundError(Exception):
    """Raised when a requested Task ID does not exist."""

    def __init__(self, task_id: int) -> None:
        self.task_id = task_id
        super().__init__(f"Task with id {task_id} was not found.")


class CategoryNotFoundError(Exception):
    """Raised when a requested Category ID does not exist."""

    def __init__(self, category_id: int) -> None:
        self.category_id = category_id
        super().__init__(f"Category with id {category_id} was not found.")


class DuplicateCategoryError(Exception):
    """Raised when attempting to create a Category whose name already exists."""

    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"Category '{name}' already exists.")


def problem_response(
    *,
    request: Request,
    status_code: int,
    title: str,
    detail: str,
    problem_type: str,
    errors: list[dict[str, Any]] | None = None,
) -> JSONResponse:
    """Build a consistent RFC 9457 Problem Details JSON response without internal leaks."""
    payload: dict[str, Any] = {
        "type": problem_type,
        "title": title,
        "status": status_code,
        "detail": detail,
        "instance": str(request.url.path),
    }
    if errors is not None:
        payload["errors"] = errors
    return JSONResponse(
        status_code=status_code,
        content=payload,
        media_type=PROBLEM_MEDIA_TYPE,
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Attach Problem Details exception handlers to the FastAPI application."""

    @app.exception_handler(TaskNotFoundError)
    async def handle_task_not_found(request: Request, exc: TaskNotFoundError) -> JSONResponse:
        return problem_response(
            request=request,
            status_code=status.HTTP_404_NOT_FOUND,
            title="Task Not Found",
            detail=str(exc),
            problem_type="https://api.example.com/problems/task-not-found",
        )

    @app.exception_handler(CategoryNotFoundError)
    async def handle_category_not_found(
        request: Request, exc: CategoryNotFoundError
    ) -> JSONResponse:
        return problem_response(
            request=request,
            status_code=status.HTTP_404_NOT_FOUND,
            title="Category Not Found",
            detail=str(exc),
            problem_type="https://api.example.com/problems/category-not-found",
        )

    @app.exception_handler(DuplicateCategoryError)
    async def handle_duplicate_category(
        request: Request, exc: DuplicateCategoryError
    ) -> JSONResponse:
        return problem_response(
            request=request,
            status_code=status.HTTP_409_CONFLICT,
            title="Duplicate Category",
            detail=str(exc),
            problem_type="https://api.example.com/problems/duplicate-category",
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        sanitized_errors = [
            {
                "loc": [str(part) for part in err.get("loc", ())],
                "msg": err.get("msg", "Invalid value"),
                "type": err.get("type", "validation_error"),
            }
            for err in exc.errors()
        ]
        return problem_response(
            request=request,
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            title="Validation Error",
            detail="One or more request fields failed validation.",
            problem_type="https://api.example.com/problems/validation-error",
            errors=sanitized_errors,
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        detail = exc.detail if isinstance(exc.detail, str) else "HTTP request error."
        return problem_response(
            request=request,
            status_code=exc.status_code,
            title="HTTP Error",
            detail=detail,
            problem_type=f"https://httpstatuses.com/{exc.status_code}",
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(request: Request, _exc: Exception) -> JSONResponse:
        # Never expose stack traces or raw DB/internal errors to API clients.
        return problem_response(
            request=request,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            title="Internal Server Error",
            detail="An unexpected internal error occurred. Please contact support.",
            problem_type="https://api.example.com/problems/internal-server-error",
        )
