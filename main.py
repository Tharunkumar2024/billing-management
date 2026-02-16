"""
This module provides main entry for the Billing System API.
"""

import logging
from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from app import models
from app.api.router import router
from app.database.database import get_session, engine
from app.seeds import seed_products, seed_denominations
from app.core import env_vars, boolean_constants
from utils.global_handlers.error_handler import (
    handle_http_exception,
    handle_internal_server_error,
    handle_validation_error,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle schema creation and seed data via lifespan event."""
    try:
        db = get_session()
        if engine:
            models.Base.metadata.create_all(bind=engine)
        logger.info("Database schema created or already exists.")
        if env_vars.ENABLE_SEED == boolean_constants.TRUE:
            seed_products(db)
            seed_denominations(db)
        db.close()

        if env_vars.ENABLE_EMAIL != boolean_constants.TRUE:
            logger.warning(
                "Email sending is DISABLED (ENABLE_EMAIL=%s). "
                "Set ENABLE_EMAIL=TRUE in .env to enable invoice emails.",
                env_vars.ENABLE_EMAIL,
            )
    except Exception as e:
        logger.error("Error during startup: %s", e, exc_info=True)
    yield


app = FastAPI(
    lifespan=lifespan,
    title="Billing System",
    description="A simple billing system with product management, "
                "bill generation, and purchase history.",
    version="1.0.0",
)

app.include_router(router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=env_vars.CORS_ALLOW_ORIGINS,
    allow_credentials=env_vars.CORS_ALLOW_CREDENTIALS,
    allow_methods=env_vars.CORS_ALLOW_METHODS,
    allow_headers=env_vars.CORS_ALLOW_HEADERS,
)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request, exception: StarletteHTTPException
) -> None:
    """Handle expected HTTP errors (404, 409, 400, etc.)."""
    return await handle_http_exception(request, exception)


@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request, exception: Exception
) -> None:
    """Handle unexpected server errors."""
    return await handle_internal_server_error(request, exception)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exception: RequestValidationError
) -> None:
    """Handle Pydantic validation errors."""
    return await handle_validation_error(request, exception)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
