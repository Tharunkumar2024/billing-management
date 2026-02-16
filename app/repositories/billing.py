"""
This module provides billing & denomination repository functions.
"""

from sqlalchemy.orm import Session, joinedload
from app.models.bills import Bill, BillItem
from app.models.denominations import ShopDenomination


# ---------------------------------------------------------------------------
# Bill helpers
# ---------------------------------------------------------------------------

def create_bill(db: Session, bill_data: dict, items_data: list[dict]) -> Bill:
    """Create a bill together with its line items in a single transaction."""
    db_bill = Bill(
        customer_email=bill_data["customer_email"],
        total_without_tax=bill_data["total_without_tax"],
        total_tax=bill_data["total_tax"],
        net_price=bill_data["net_price"],
        rounded_net_price=bill_data["rounded_net_price"],
        cash_paid=bill_data["cash_paid"],
        balance=bill_data["balance"],
    )
    db.add(db_bill)
    db.flush()

    for item in items_data:
        db_item = BillItem(bill_id=db_bill.id, **item)
        db.add(db_item)

    db.commit()
    db.refresh(db_bill)
    return db_bill


def get_bill_by_id(db: Session, bill_id: int) -> Bill | None:
    """Fetch a single bill (with items eagerly loaded)."""
    return (
        db.query(Bill)
        .options(joinedload(Bill.items))
        .filter(Bill.id == bill_id)
        .first()
    )


def get_bills_by_customer_email(db: Session, customer_email: str) -> list[Bill]:
    """Return all bills for a given customer, newest first."""
    return (
        db.query(Bill)
        .filter(Bill.customer_email == customer_email)
        .order_by(Bill.created_at.desc())
        .all()
    )


def get_all_bills(db: Session) -> list[Bill]:
    """Return every bill, newest first."""
    return (
        db.query(Bill)
        .order_by(Bill.created_at.desc())
        .all()
    )


# ---------------------------------------------------------------------------
# Denomination helpers
# ---------------------------------------------------------------------------

def get_all_denominations(db: Session) -> list[ShopDenomination]:
    """Return all shop denominations, highest value first."""
    return (
        db.query(ShopDenomination)
        .order_by(ShopDenomination.value.desc())
        .all()
    )


def get_denomination_by_value(db: Session, value: float) -> ShopDenomination | None:
    """Look up a single denomination row by its face value."""
    return (
        db.query(ShopDenomination)
        .filter(ShopDenomination.value == value)
        .first()
    )


def update_denominations_from_input(
    db: Session,
    denominations: list[dict],
) -> None:
    """Add customer-paid denomination counts to the shop's stock."""
    for denom_input in denominations:
        denom = get_denomination_by_value(db, denom_input["value"])
        if denom:
            denom.count += denom_input["count"]
    db.commit()


def deduct_denominations(db: Session, breakdown: list[dict]) -> None:
    """Subtract denominations given as change to the customer."""
    for item in breakdown:
        denom = get_denomination_by_value(db, item["value"])
        if denom:
            denom.count -= item["count"]
    db.commit()
