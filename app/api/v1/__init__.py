"""
This module provides main imports.
"""

from app.api.v1.products import router as products_router
from app.api.v1.billing import router as billing_router
from app.api.v1.pages import router as pages_router

__all__ = [
    "products_router",
    "billing_router",
    "pages_router",
]
