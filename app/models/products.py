"""
This module provides the Product model.
"""

from sqlalchemy import Column, String, Integer, Float
from app.models.base_model import BaseModel


class Product(BaseModel):
    __tablename__ = "products"

    name = Column(String(255), nullable=False)
    product_id = Column(String(50), unique=True, nullable=False, index=True)
    available_stocks = Column(Integer, nullable=False, default=0)
    price = Column(Float, nullable=False)
    tax_percentage = Column(Float, nullable=False, default=0.0)
