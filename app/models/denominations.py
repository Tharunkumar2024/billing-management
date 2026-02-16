"""
This module provides the ShopDenomination model.
Tracks the count of each denomination available in the shop.
"""

from sqlalchemy import Column, Integer, Float
from app.models.base_model import BaseModel


class ShopDenomination(BaseModel):
    __tablename__ = "shop_denominations"

    value = Column(Float, unique=True, nullable=False)
    count = Column(Integer, nullable=False, default=0)
