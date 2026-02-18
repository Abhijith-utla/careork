"""
Centralized API exceptions and handlers.

Use these in routes for consistent error responses and OpenAPI docs.
"""

from uuid import UUID

from fastapi import HTTPException


class CareOrchestratorError(HTTPException):
    """Base for API errors with consistent body shape."""

    def __init__(
        self,
        status_code: int,
        detail: str,
        error_code: str | None = None,
    ):
        super().__init__(status_code=status_code, detail=detail)
        self.error_code = error_code or "ERROR"


def not_found(resource: str, id: UUID | str) -> HTTPException:
    return HTTPException(
        status_code=404,
        detail=f"{resource} not found: {id}",
    )


def bad_request(detail: str) -> HTTPException:
    return HTTPException(status_code=400, detail=detail)
