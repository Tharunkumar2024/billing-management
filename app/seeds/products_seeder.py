"""
This module provides product seed data.
"""

from sqlalchemy.orm import Session
from app.models.products import Product


def seed_products(db: Session) -> None:
    """Seed the database with sample products."""
    products_data = [
        {
            "name": "Notebook",
            "product_id": "P001",
            "available_stocks": 100,
            "price": 150.00,
            "tax_percentage": 12.0,
        },
        {
            "name": "Pen",
            "product_id": "P002",
            "available_stocks": 500,
            "price": 20.00,
            "tax_percentage": 5.0,
        },
        {
            "name": "Eraser",
            "product_id": "P003",
            "available_stocks": 300,
            "price": 10.00,
            "tax_percentage": 5.0,
        },
        {
            "name": "Pencil Box",
            "product_id": "P004",
            "available_stocks": 80,
            "price": 250.00,
            "tax_percentage": 18.0,
        },
        {
            "name": "Geometry Set",
            "product_id": "P005",
            "available_stocks": 60,
            "price": 350.00,
            "tax_percentage": 18.0,
        },
        {
            "name": "Ruler",
            "product_id": "P006",
            "available_stocks": 200,
            "price": 30.00,
            "tax_percentage": 5.0,
        },
        {
            "name": "Calculator",
            "product_id": "P007",
            "available_stocks": 40,
            "price": 500.00,
            "tax_percentage": 12.0,
        },
        {
            "name": "Backpack",
            "product_id": "P008",
            "available_stocks": 50,
            "price": 800.00,
            "tax_percentage": 18.0,
        },
    ]

    for product_data in products_data:
        existing = (
            db.query(Product)
            .filter_by(product_id=product_data["product_id"])
            .first()
        )
        if not existing:
            product = Product(**product_data)
            db.add(product)

    db.commit()
    print("Products seeded successfully.")
