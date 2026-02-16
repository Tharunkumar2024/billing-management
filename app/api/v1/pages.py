"""
This module provides page routes (HTML template rendering).
Handles the billing form (Page 1), bill result (Page 2),
and purchase history views.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.services import billing as billing_service
from app.services.email_service import send_invoice_email
from app.repositories import products as product_repo
from app.repositories import billing as billing_repo_fn
from app.schemas import BillingRequest, BillItemInput, DenominationInput

templates = Jinja2Templates(directory="app/templates")

router = APIRouter()

PAGE_TAG = "Pages"

DEFAULT_DENOMINATIONS = [500, 50, 20, 10, 5, 2, 1]


@router.get(
    "/",
    tags=[PAGE_TAG],
    response_class=HTMLResponse,
)
async def billing_form_page(
    request: Request,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Render the billing form (Page 1)."""
    products = product_repo.get_all_products(db)
    denominations = billing_repo_fn.get_all_denominations(db)

    denom_values = (
        [int(d.value) for d in denominations]
        if denominations
        else DEFAULT_DENOMINATIONS
    )

    return templates.TemplateResponse(
        "billing_form.html",
        {
            "request": request,
            "products": products,
            "denominations": sorted(denom_values, reverse=True),
        },
    )


@router.post(
    "/generate-bill",
    tags=[PAGE_TAG],
    response_class=HTMLResponse,
)
async def generate_bill_page(
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """
    Process billing form submission and render the bill result (Page 2).
    Sends invoice email asynchronously in the background.
    """
    form_data = await request.form()

    customer_email = form_data.get("customer_email", "")
    cash_paid = float(form_data.get("cash_paid", 0))

    # Parse product items from form and merge duplicates
    product_ids = form_data.getlist("product_id[]")
    quantities = form_data.getlist("quantity[]")

    merged_items: dict[str, int] = {}
    for pid, qty in zip(product_ids, quantities):
        if pid and qty:
            pid_str = str(pid)
            merged_items[pid_str] = merged_items.get(pid_str, 0) + int(qty)

    items = [
        BillItemInput(product_id=pid, quantity=qty)
        for pid, qty in merged_items.items()
    ]

    if not items:
        return templates.TemplateResponse(
            "billing_form.html",
            {
                "request": request,
                "products": [],
                "denominations": DEFAULT_DENOMINATIONS,
                "error": "Please add at least one product to the bill.",
            },
        )

    # Parse denominations from form
    denominations: list[DenominationInput] = []
    for denom_value in DEFAULT_DENOMINATIONS:
        count_str = form_data.get(f"denom_{denom_value}", "0")
        count = int(count_str) if count_str else 0
        if count > 0:
            denominations.append(
                DenominationInput(value=float(denom_value), count=count)
            )

    billing_request = BillingRequest(
        customer_email=customer_email,
        items=items,
        denominations=denominations,
        cash_paid=cash_paid,
    )

    # Call service — catches HTTPException to show error on form page
    try:
        bill = await billing_service.generate_bill(db, billing_request)
    except HTTPException as exc:
        products = product_repo.get_all_products(db)
        shop_denoms = billing_repo_fn.get_all_denominations(db)
        denom_values = (
            [int(d.value) for d in shop_denoms]
            if shop_denoms
            else DEFAULT_DENOMINATIONS
        )
        return templates.TemplateResponse(
            "billing_form.html",
            {
                "request": request,
                "products": products,
                "denominations": sorted(denom_values, reverse=True),
                "error": exc.detail,
            },
        )

    # Send invoice email in the background (asynchronously)
    background_tasks.add_task(send_invoice_email, bill)

    return templates.TemplateResponse(
        "bill_result.html",
        {
            "request": request,
            "bill": bill,
        },
    )


@router.get(
    "/purchases",
    tags=[PAGE_TAG],
    response_class=HTMLResponse,
)
async def purchase_history_page(
    request: Request,
    email: str = "",
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Render the purchase history page. Optionally filter by email."""
    purchases = (
        billing_repo_fn.get_bills_by_customer_email(db, email)
        if email
        else []
    )

    return templates.TemplateResponse(
        "purchase_history.html",
        {
            "request": request,
            "purchases": purchases,
            "search_email": email,
        },
    )


@router.get(
    "/purchases/{bill_id}",
    tags=[PAGE_TAG],
    response_class=HTMLResponse,
)
async def purchase_detail_page(
    request: Request,
    bill_id: int,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    """Render the purchase detail page for a specific bill."""
    bill = await billing_service.get_bill_detail(db, bill_id)

    if not bill:
        return templates.TemplateResponse(
            "purchase_history.html",
            {
                "request": request,
                "purchases": [],
                "search_email": "",
                "error": f"Bill #{bill_id} not found.",
            },
        )

    return templates.TemplateResponse(
        "purchase_detail.html",
        {
            "request": request,
            "bill": bill,
        },
    )
