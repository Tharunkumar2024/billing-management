"""
This module provides product API routes (CRUD).
"""

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.services import products as product_service
from app.schemas import ProductCreateRequest, ProductUpdateRequest, ProductResponse
from app.schemas.commons import CommonResponse
from app.database.database import get_db

router = APIRouter(prefix="/products")

API_TAG = "Products"
RESPONSE_MODEL = ProductResponse


@router.post(
    "",
    tags=[API_TAG],
    response_model=CommonResponse[RESPONSE_MODEL],
    status_code=201,
)
async def create_product(
    product: ProductCreateRequest,
    db: Session = Depends(get_db),
) -> JSONResponse:
    """Create a new product."""
    return await product_service.create_product(db, product)


@router.get(
    "",
    tags=[API_TAG],
    response_model=CommonResponse[list[RESPONSE_MODEL]],
)
async def get_all_products(
    db: Session = Depends(get_db),
) -> JSONResponse:
    """Get all products."""
    return await product_service.get_all_products(db)


@router.get(
    "/{product_id}",
    tags=[API_TAG],
    response_model=CommonResponse[RESPONSE_MODEL],
)
async def get_product_by_id(
    product_id: int,
    db: Session = Depends(get_db),
) -> JSONResponse:
    """Get a product by its database ID."""
    return await product_service.get_product_by_id(db, product_id)


@router.patch(
    "/{product_id}",
    tags=[API_TAG],
    response_model=CommonResponse[RESPONSE_MODEL],
)
async def update_product_by_id(
    product_id: int,
    product: ProductUpdateRequest,
    db: Session = Depends(get_db),
) -> JSONResponse:
    """Update a product by its database ID."""
    return await product_service.update_product_by_id(db, product_id, product)


@router.delete(
    "/{product_id}",
    tags=[API_TAG],
    response_model=CommonResponse[RESPONSE_MODEL],
)
async def delete_product_by_id(
    product_id: int,
    db: Session = Depends(get_db),
) -> JSONResponse:
    """Delete a product by its database ID."""
    return await product_service.delete_product_by_id(db, product_id)
