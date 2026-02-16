"""
This module provides billing API routes (JSON endpoints).
"""

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.services import billing as billing_service
from app.schemas import BillResponse, PurchaseListResponse
from app.schemas.commons import CommonResponse
from app.database.database import get_db

router = APIRouter(prefix="/billing")

API_TAG = "Billing"


@router.get(
    "/{bill_id}",
    tags=[API_TAG],
    response_model=CommonResponse[BillResponse],
)
async def get_bill_by_id(
    bill_id: int,
    db: Session = Depends(get_db),
) -> JSONResponse:
    """Get a bill by its database ID."""
    return await billing_service.get_bill_by_id(db, bill_id)


@router.get(
    "/purchases/{customer_email}",
    tags=[API_TAG],
    response_model=CommonResponse[list[PurchaseListResponse]],
)
async def get_purchases_by_email(
    customer_email: str,
    db: Session = Depends(get_db),
) -> JSONResponse:
    """Get all purchases for a customer by email."""
    return await billing_service.get_purchases_by_email(db, customer_email)
