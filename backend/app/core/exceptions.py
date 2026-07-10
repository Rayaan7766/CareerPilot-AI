"""Application-wide error handling.

Services and repositories raise `AppError` subclasses instead of returning
sentinel values or raising raw `Exception`s. That keeps error-to-HTTP-status
mapping in exactly one place (this file) instead of scattered `try/except`
blocks in every endpoint, and it means a domain error (e.g. "resume not
found") never accidentally leaks a stack trace or a raw SQL error to a client.
"""

import logging

from fastapi import Request, status
from fastapi.responses import JSONResponse

logger = logging.getLogger("app.errors")


class AppError(Exception):
    """Base class for all application-raised (i.e. expected) errors."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "internal_error"

    def __init__(self, message: str | None = None) -> None:
        self.message = message or "An unexpected error occurred."
        super().__init__(self.message)


class NotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "not_found"


class ValidationAppError(AppError):
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
    error_code = "validation_error"


class UnauthorizedError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "unauthorized"


class ForbiddenError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = "forbidden"


class ConflictError(AppError):
    status_code = status.HTTP_409_CONFLICT
    error_code = "conflict"


class DependencyUnavailableError(AppError):
    """Raised when a downstream dependency (DB, Redis, an LLM provider, ...)
    is unreachable. Mapped to 503 so load balancers / clients know to retry
    rather than treating it as a client error.
    """

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    error_code = "dependency_unavailable"


async def app_error_handler(request: Request, exc: Exception) -> JSONResponse:
    # Starlette's `add_exception_handler` is typed against the base
    # `Exception`, even though it dispatches to this handler only for the
    # specific class it's registered against (`AppError`, below). The assert
    # documents that invariant and gives mypy a real `AppError` to work with.
    assert isinstance(exc, AppError)
    logger.warning(
        "app_error",
        extra={"path": request.url.path, "error_code": exc.error_code},
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.error_code, "message": exc.message}},
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    # Anything reaching here is, by definition, a bug: log the full
    # traceback server-side but never reflect internals back to the client.
    logger.exception("unhandled_exception", extra={"path": request.url.path})
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "internal_error",
                "message": "An unexpected error occurred.",
            }
        },
    )
