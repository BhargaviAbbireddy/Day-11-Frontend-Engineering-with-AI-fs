"""Domain exceptions and RFC 9457 Problem Details JSON exception handlers."""

from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

PROBLEM_MEDIA_TYPE = "application/problem+json"


class ApiProblemError(Exception):
    """Base domain error mapped cleanly to an RFC 9457 Problem Details response."""

    def __init__(
        self,
        *,
        status_code: int,
        title: str,
        detail: str,
        problem_type: str,
    ) -> None:
        self.status_code = status_code
        self.title = title
        self.detail = detail
        self.problem_type = problem_type
        super().__init__(detail)


class ResourceNotFoundError(ApiProblemError):
    def __init__(self, resource: str, resource_id: int) -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            title=f"{resource} Not Found",
            detail=f"{resource} with id {resource_id} was not found.",
            problem_type=f"https://api.example.com/problems/{resource.lower()}-not-found",
        )


class ConflictProblemError(ApiProblemError):
    def __init__(self, title: str, detail: str, slug: str = "conflict") -> None:
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            title=title,
            detail=detail,
            problem_type=f"https://api.example.com/problems/{slug}",
        )


def build_problem_response(
    *,
    request: Request,
    status_code: int,
    title: str,
    detail: str,
    problem_type: str,
    errors: list[dict[str, Any]] | None = None,
) -> JSONResponse:
    body: dict[str, Any] = {
        "type": problem_type,
        "title": title,
        "status": status_code,
        "detail": detail,
        "instance": str(request.url.path),
    }
    if errors is not None:
        body["errors"] = errors
    return JSONResponse(status_code=status_code, content=body, media_type=PROBLEM_MEDIA_TYPE)


def register_exception_handlers(app: FastAPI) -> None:
    """Register uniform Problem Details handlers without leaking internal details."""

    @app.exception_handler(ApiProblemError)
    async def handle_domain_problem(request: Request, exc: ApiProblemError) -> JSONResponse:
        return build_problem_response(
            request=request,
            status_code=exc.status_code,
            title=exc.title,
            detail=exc.detail,
            problem_type=exc.problem_type,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        sanitized = [
            {
                "loc": [str(part) for part in err.get("loc", ())],
                "msg": err.get("msg", "Invalid input"),
                "type": err.get("type", "validation_error"),
            }
            for err in exc.errors()
        ]
        return build_problem_response(
            request=request,
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            title="Validation Error",
            detail="Request validation failed.",
            problem_type="https://api.example.com/problems/validation-error",
            errors=sanitized,
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        detail = exc.detail if isinstance(exc.detail, str) else "HTTP request error."
        return build_problem_response(
            request=request,
            status_code=exc.status_code,
            title="HTTP Error",
            detail=detail,
            problem_type=f"https://httpstatuses.com/{exc.status_code}",
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, _exc: Exception) -> JSONResponse:
        return build_problem_response(
            request=request,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            title="Internal Server Error",
            detail="An unexpected internal error occurred.",
            problem_type="https://api.example.com/problems/internal-server-error",
        )
