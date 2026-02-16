"""
This module provides billing service functions with calculation logic.
Uses HTTPException for expected errors (cursorrules compliance).
"""

import math
from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.repositories import products as product_repo
from app.repositories import billing as billing_repo
from app.schemas import (
    BillingRequest,
    BillResponse,
    BillItemResponse,
    DenominationBreakdown,
    PurchaseListResponse,
)
from app.schemas.commons import (
    get_bill_response,
    get_all_purchases_response,
)


def calculate_balance_denominations(
    balance: int,
    available_denominations: list[dict],
) -> list[dict]:
    """
    Greedy denomination breakdown for change, limited by shop stock.
    Returns [{"value": float, "count": int}, ...] for non-zero counts.
    """
    remaining = balance
    breakdown: list[dict] = []

    for denom in sorted(
        available_denominations, key=lambda d: d["value"], reverse=True
    ):
        if remaining <= 0:
            break
        denom_value = int(denom["value"])
        available_count = denom["count"]
        if denom_value <= 0 or available_count <= 0:
            continue

        needed = remaining // denom_value
        used = min(needed, available_count)
        if used > 0:
            breakdown.append({"value": float(denom_value), "count": used})
            remaining -= denom_value * used

    return breakdown


async def generate_bill(db: Session, billing_request: BillingRequest) -> BillResponse:
    """
    Process a billing request end-to-end.

    Raises HTTPException on validation / business-rule errors.
    Returns a BillResponse on success.
    """
    # ------------------------------------------------------------------
    # 1. Validate products & stock (guard clauses first)
    # ------------------------------------------------------------------
    items_data: list[dict] = []
    total_without_tax = 0.0
    total_tax = 0.0

    for item_input in billing_request.items:
        product = product_repo.get_product_by_product_id(
            db, item_input.product_id
        )
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product '{item_input.product_id}' not found",
            )
        if product.available_stocks < item_input.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Insufficient stock for '{product.name}' "
                    f"(available: {product.available_stocks}, "
                    f"requested: {item_input.quantity})"
                ),
            )

        purchase_price = product.price * item_input.quantity
        tax_amount = round(purchase_price * (product.tax_percentage / 100), 2)
        total_price_item = round(purchase_price + tax_amount, 2)

        total_without_tax += purchase_price
        total_tax += tax_amount

        items_data.append({
            "product_id": product.product_id,
            "product_name": product.name,
            "unit_price": product.price,
            "quantity": item_input.quantity,
            "purchase_price": round(purchase_price, 2),
            "tax_percentage": product.tax_percentage,
            "tax_amount": round(tax_amount, 2),
            "total_price": total_price_item,
        })

    # ------------------------------------------------------------------
    # 2. Calculate totals
    # ------------------------------------------------------------------
    total_without_tax = round(total_without_tax, 2)
    total_tax = round(total_tax, 2)
    net_price = round(total_without_tax + total_tax, 2)
    rounded_net_price = float(math.floor(net_price))
    balance = round(billing_request.cash_paid - rounded_net_price, 2)

    if balance < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Insufficient payment. Net price: {rounded_net_price}, "
                f"Paid: {billing_request.cash_paid}"
            ),
        )

    # ------------------------------------------------------------------
    # 3. Update shop denominations from customer payment
    # ------------------------------------------------------------------
    if billing_request.denominations:
        denom_input = [
            {"value": d.value, "count": d.count}
            for d in billing_request.denominations
        ]
        billing_repo.update_denominations_from_input(db, denom_input)

    # ------------------------------------------------------------------
    # 4. Calculate balance denomination breakdown
    # ------------------------------------------------------------------
    available_denoms = [
        {"value": d.value, "count": d.count}
        for d in billing_repo.get_all_denominations(db)
    ]
    balance_int = int(balance)
    balance_breakdown = calculate_balance_denominations(
        balance_int, available_denoms
    )

    # Deduct denominations given as change
    if balance_breakdown:
        billing_repo.deduct_denominations(db, balance_breakdown)

    # ------------------------------------------------------------------
    # 5. Reduce product stock
    # ------------------------------------------------------------------
    for item_input in billing_request.items:
        is_reduced = product_repo.reduce_stock(
            db, item_input.product_id, item_input.quantity
        )
        if not is_reduced:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to reduce stock for '{item_input.product_id}'",
            )

    # ------------------------------------------------------------------
    # 6. Persist the bill
    # ------------------------------------------------------------------
    bill_data = {
        "customer_email": billing_request.customer_email,
        "total_without_tax": total_without_tax,
        "total_tax": total_tax,
        "net_price": net_price,
        "rounded_net_price": rounded_net_price,
        "cash_paid": billing_request.cash_paid,
        "balance": balance,
    }
    db_bill = billing_repo.create_bill(db, bill_data, items_data)

    # ------------------------------------------------------------------
    # 7. Build and return response object (RORO pattern)
    # ------------------------------------------------------------------
    bill_items_response = [
        BillItemResponse(
            product_id=item["product_id"],
            product_name=item["product_name"],
            unit_price=item["unit_price"],
            quantity=item["quantity"],
            purchase_price=item["purchase_price"],
            tax_percentage=item["tax_percentage"],
            tax_amount=item["tax_amount"],
            total_price=item["total_price"],
        )
        for item in items_data
    ]

    denom_breakdown_response = [
        DenominationBreakdown(value=d["value"], count=d["count"])
        for d in balance_breakdown
    ]

    return BillResponse(
        id=db_bill.id,
        customer_email=db_bill.customer_email,
        items=bill_items_response,
        total_without_tax=total_without_tax,
        total_tax=total_tax,
        net_price=net_price,
        rounded_net_price=rounded_net_price,
        cash_paid=billing_request.cash_paid,
        balance=balance,
        balance_denominations=denom_breakdown_response,
        created_at=db_bill.created_at,
    )


async def get_bill_by_id(db: Session, bill_id: int) -> JSONResponse:
    """Get a single bill. Raises 404 if not found."""
    db_bill = billing_repo.get_bill_by_id(db, bill_id)
    if not db_bill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bill not found",
        )

    bill_items = [BillItemResponse.model_validate(item) for item in db_bill.items]
    response = BillResponse(
        id=db_bill.id,
        customer_email=db_bill.customer_email,
        items=bill_items,
        total_without_tax=db_bill.total_without_tax,
        total_tax=db_bill.total_tax,
        net_price=db_bill.net_price,
        rounded_net_price=db_bill.rounded_net_price,
        cash_paid=db_bill.cash_paid,
        balance=db_bill.balance,
        balance_denominations=[],
        created_at=db_bill.created_at,
    )
    return get_bill_response(response)


async def get_purchases_by_email(
    db: Session,
    customer_email: str,
) -> JSONResponse:
    """Get all purchases/bills for a given customer email."""
    bills = billing_repo.get_bills_by_customer_email(db, customer_email)
    response = [
        PurchaseListResponse(
            id=bill.id,
            customer_email=bill.customer_email,
            rounded_net_price=bill.rounded_net_price,
            created_at=bill.created_at,
        )
        for bill in bills
    ]
    return get_all_purchases_response(response)


async def get_bill_detail(db: Session, bill_id: int) -> BillResponse | None:
    """Get bill detail as a Pydantic model (for template rendering)."""
    db_bill = billing_repo.get_bill_by_id(db, bill_id)
    if not db_bill:
        return None

    bill_items = [BillItemResponse.model_validate(item) for item in db_bill.items]
    return BillResponse(
        id=db_bill.id,
        customer_email=db_bill.customer_email,
        items=bill_items,
        total_without_tax=db_bill.total_without_tax,
        total_tax=db_bill.total_tax,
        net_price=db_bill.net_price,
        rounded_net_price=db_bill.rounded_net_price,
        cash_paid=db_bill.cash_paid,
        balance=db_bill.balance,
        balance_denominations=[],
        created_at=db_bill.created_at,
    )
