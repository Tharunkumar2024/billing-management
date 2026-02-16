"""
This module provides global error handlers for the API.
Uses proper logging instead of print statements.
Formats all errors into a consistent response structure.
"""

import logging
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


async def handle_http_exception(
    request: Request,
    exception: StarletteHTTPException
) -> JSONResponse:
    """Handle expected HTTP errors (raised via HTTPException)."""
    log_fn = logger.error if exception.status_code >= 500 else logger.info
    log_fn(
        "HTTP %d at %s %s: %s",
        exception.status_code,
        request.method,
        request.url,
        exception.detail,
    )
    return JSONResponse(
        status_code=exception.status_code,
        content={
            "status": "error",
            "message": str(exception.detail),
        },
    )


async def handle_validation_error(
    request: Request,
    exception: RequestValidationError
) -> JSONResponse:
    """Handle Pydantic / request validation errors."""
    logger.warning(
        "Validation error at %s %s: %s",
        request.method,
        request.url,
        exception.errors(),
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "status": "error",
            "message": "Validation Error",
            "errors": exception.errors(),
        },
    )


async def handle_internal_server_error(
    request: Request,
    exception: Exception
) -> JSONResponse:
    """Handle unexpected / unhandled server errors."""
    logger.error(
        "Internal error at %s %s: %s",
        request.method,
        request.url,
        str(exception),
        exc_info=True,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "status": "error",
            "message": "Internal Server Error",
        },
    )
