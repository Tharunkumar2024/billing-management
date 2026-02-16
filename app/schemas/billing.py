"""
This module provides billing schemas.
"""

from datetime import datetime
from pydantic import BaseModel, Field, EmailStr


class BillItemInput(BaseModel):
    product_id: str = Field(...)
    quantity: int = Field(..., gt=0)


class DenominationInput(BaseModel):
    value: float = Field(...)
    count: int = Field(..., ge=0)


class BillingRequest(BaseModel):
    customer_email: EmailStr = Field(...)
    items: list[BillItemInput] = Field(..., min_length=1)
    denominations: list[DenominationInput] = Field(default=[])
    cash_paid: float = Field(..., ge=0)


class BillItemResponse(BaseModel):
    product_id: str
    product_name: str
    unit_price: float
    quantity: int
    purchase_price: float
    tax_percentage: float
    tax_amount: float
    total_price: float

    class Config:
        from_attributes = True


class DenominationBreakdown(BaseModel):
    value: float
    count: int


class BillResponse(BaseModel):
    id: int
    customer_email: str
    items: list[BillItemResponse]
    total_without_tax: float
    total_tax: float
    net_price: float
    rounded_net_price: float
    cash_paid: float
    balance: float
    balance_denominations: list[DenominationBreakdown] = []
    created_at: datetime | None = None

    class Config:
        from_attributes = True
        json_encoders = {datetime: lambda v: v.isoformat()}


class PurchaseListResponse(BaseModel):
    id: int
    customer_email: str
    rounded_net_price: float
    created_at: datetime | None = None

    class Config:
        from_attributes = True
        json_encoders = {datetime: lambda v: v.isoformat()}
