"""
This module provides service imports.
Services are now plain function modules — import as namespaces:
    from app.services import products as product_service
    from app.services import billing as billing_service
"""

from app.services import products  # noqa: F401
from app.services import billing   # noqa: F401
from app.services.email_service import send_invoice_email  # noqa: F401
