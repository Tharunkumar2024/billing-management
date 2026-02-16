"""
This module provides denomination seed data.
Seeds the default shop denominations with initial counts.
"""

from sqlalchemy.orm import Session
from app.models.denominations import ShopDenomination


def seed_denominations(db: Session) -> None:
    """Seed the database with default denomination values."""
    denominations_data = [
        {"value": 500.0, "count": 50},
        {"value": 50.0, "count": 100},
        {"value": 20.0, "count": 100},
        {"value": 10.0, "count": 200},
        {"value": 5.0, "count": 200},
        {"value": 2.0, "count": 300},
        {"value": 1.0, "count": 500},
    ]

    for denom_data in denominations_data:
        existing = (
            db.query(ShopDenomination)
            .filter_by(value=denom_data["value"])
            .first()
        )
        if not existing:
            denomination = ShopDenomination(**denom_data)
            db.add(denomination)

    db.commit()
    print("Denominations seeded successfully.")
