"""
This module provides billing response schemas.
"""

from fastapi.responses import JSONResponse
from app.schemas import BillResponse, PurchaseListResponse
from app.schemas.commons.base_response import CommonResponse


def create_bill_response(
    data: BillResponse, meta: dict | None = None
) -> JSONResponse:
    return CommonResponse[BillResponse].create(data, meta)


def get_bill_response(
    data: BillResponse, meta: dict | None = None
) -> JSONResponse:
    return CommonResponse[BillResponse].fetch(data, meta)


def get_all_purchases_response(
    data: list[PurchaseListResponse],
    meta: dict | None = None
) -> JSONResponse:
    return CommonResponse[list[PurchaseListResponse]].fetch(data, meta)
