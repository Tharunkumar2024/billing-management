"""
This module provides product schemas.
"""

from datetime import datetime
from pydantic import BaseModel, Field


class ProductBase(BaseModel):
    name: str = Field(..., max_length=255)
    product_id: str = Field(..., max_length=50)
    available_stocks: int = Field(..., ge=0)
    price: float = Field(..., gt=0)
    tax_percentage: float = Field(..., ge=0)


class ProductCreateRequest(ProductBase):
    pass


class ProductUpdateRequest(BaseModel):
    name: str | None = Field(None, max_length=255)
    available_stocks: int | None = Field(None, ge=0)
    price: float | None = Field(None, gt=0)
    tax_percentage: float | None = Field(None, ge=0)


class ProductResponse(ProductBase):
    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        from_attributes = True
        json_encoders = {datetime: lambda v: v.isoformat()}
