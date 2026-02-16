"""
This module provides product service functions.
Uses HTTPException for expected errors (cursorrules compliance).
"""

from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.repositories import products as product_repo
from app.schemas import (
    ProductCreateRequest,
    ProductUpdateRequest,
    ProductResponse,
)
from app.schemas.commons import (
    create_product_response,
    get_all_product_response,
    get_product_response,
    update_product_response,
    delete_product_response,
)


async def create_product(
    db: Session,
    product: ProductCreateRequest,
) -> JSONResponse:
    """Create a new product. Raises 409 if product_id already exists."""
    existing = product_repo.get_product_by_product_id(db, product.product_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Product with ID '{product.product_id}' already exists",
        )
    product_data = product.model_dump()
    db_product = product_repo.create_product(db, product_data)
    response = ProductResponse.model_validate(db_product)
    return create_product_response(response)


async def get_all_products(db: Session) -> JSONResponse:
    """Return every product in the catalogue."""
    products = product_repo.get_all_products(db)
    response = [ProductResponse.model_validate(p) for p in products]
    return get_all_product_response(response)


async def get_product_by_id(db: Session, product_db_id: int) -> JSONResponse:
    """Return a single product. Raises 404 if not found."""
    product = product_repo.get_product_by_id(db, product_db_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    response = ProductResponse.model_validate(product)
    return get_product_response(response)


async def update_product_by_id(
    db: Session,
    product_db_id: int,
    product: ProductUpdateRequest,
) -> JSONResponse:
    """Partially update a product. Raises 400 / 404 as appropriate."""
    product_data = {
        k: v
        for k, v in product.model_dump(exclude_unset=True).items()
        if v is not None
    }
    if not product_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )
    db_product = product_repo.update_product(db, product_db_id, product_data)
    if not db_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    response = ProductResponse.model_validate(db_product)
    return update_product_response(response)


async def delete_product_by_id(
    db: Session,
    product_db_id: int,
) -> JSONResponse:
    """Delete a product. Raises 404 if not found."""
    db_product = product_repo.delete_product(db, product_db_id)
    if not db_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    response = ProductResponse.model_validate(db_product)
    return delete_product_response(response)
