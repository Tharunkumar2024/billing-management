"""
This module provides product repository functions.
Each function receives a db Session (dependency-injected) — no class needed.
"""

from sqlalchemy.orm import Session
from app.models.products import Product


def create_product(db: Session, product_data: dict) -> Product:
    """Insert a new product and return the persisted instance."""
    db_product = Product(**product_data)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def get_product_by_id(db: Session, product_db_id: int) -> Product | None:
    """Look up a product by its internal database ID."""
    return (
        db.query(Product)
        .filter(Product.id == product_db_id)
        .first()
    )


def get_product_by_product_id(db: Session, product_id: str) -> Product | None:
    """Look up a product by its business product_id (e.g. 'P001')."""
    return (
        db.query(Product)
        .filter(Product.product_id == product_id)
        .first()
    )


def get_all_products(db: Session) -> list[Product]:
    """Return every product in the catalogue."""
    return db.query(Product).all()


def update_product(
    db: Session,
    product_db_id: int,
    product_data: dict,
) -> Product | None:
    """Apply partial updates to an existing product."""
    db_product = get_product_by_id(db, product_db_id)
    if not db_product:
        return None
    product_data.pop("updated_at", None)
    for key, value in product_data.items():
        setattr(db_product, key, value)
    db.commit()
    db.refresh(db_product)
    return db_product


def delete_product(db: Session, product_db_id: int) -> Product | None:
    """Delete a product by database ID; return the deleted row or None."""
    db_product = get_product_by_id(db, product_db_id)
    if not db_product:
        return None
    db.delete(db_product)
    db.commit()
    return db_product


def reduce_stock(db: Session, product_id: str, quantity: int) -> bool:
    """Reduce available stock after a purchase. Returns False on failure."""
    db_product = get_product_by_product_id(db, product_id)
    if not db_product:
        return False
    if db_product.available_stocks < quantity:
        return False
    db_product.available_stocks -= quantity
    db.commit()
    db.refresh(db_product)
    return True
