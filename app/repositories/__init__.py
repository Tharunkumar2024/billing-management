"""
This module provides repository imports.
Repositories are now plain function modules — import as namespaces:
    from app.repositories import products as product_repo
    from app.repositories import billing as billing_repo
"""

from app.repositories import products  # noqa: F401
from app.repositories import billing   # noqa: F401
