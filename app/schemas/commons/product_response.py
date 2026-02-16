"""
This module provides product response helper functions.
"""

from fastapi.responses import JSONResponse
from app.schemas import ProductResponse
from app.schemas.commons.base_response import CommonResponse


def create_product_response(
    data: ProductResponse, meta: dict | None = None
) -> JSONResponse:
    return CommonResponse[ProductResponse].create(data, meta)


def get_product_response(
    data: ProductResponse, meta: dict | None = None
) -> JSONResponse:
    return CommonResponse[ProductResponse].fetch(data, meta)


def get_all_product_response(
    data: list[ProductResponse],
    meta: dict | None = None
) -> JSONResponse:
    return CommonResponse[list[ProductResponse]].fetch(data, meta)


def update_product_response(
    data: ProductResponse, meta: dict | None = None
) -> JSONResponse:
    return CommonResponse[ProductResponse].update(data, meta)


def delete_product_response(
    data: ProductResponse, meta: dict | None = None
) -> JSONResponse:
    return CommonResponse[ProductResponse].delete(data, meta)
