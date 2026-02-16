"""
This module provides all routers.
"""

from fastapi import APIRouter
from app.api.v1 import products_router, billing_router, pages_router

router = APIRouter()

# API routes under /api/v1
api_router = APIRouter(prefix="/api")
api_router.include_router(products_router, prefix="/v1")
api_router.include_router(billing_router, prefix="/v1")

# Page routes at root level (HTML templates)
router.include_router(pages_router)
router.include_router(api_router)
