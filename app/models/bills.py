"""
This module provides the Bill and BillItem models.
"""

from sqlalchemy import Column, String, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base_model import BaseModel


class Bill(BaseModel):
    __tablename__ = "bills"

    customer_email = Column(String(255), nullable=False, index=True)
    total_without_tax = Column(Float, nullable=False, default=0.0)
    total_tax = Column(Float, nullable=False, default=0.0)
    net_price = Column(Float, nullable=False, default=0.0)
    rounded_net_price = Column(Float, nullable=False, default=0.0)
    cash_paid = Column(Float, nullable=False, default=0.0)
    balance = Column(Float, nullable=False, default=0.0)

    items = relationship("BillItem", back_populates="bill", lazy="joined")


class BillItem(BaseModel):
    __tablename__ = "bill_items"

    bill_id = Column(Integer, ForeignKey("bills.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(String(50), nullable=False)
    product_name = Column(String(255), nullable=False)
    unit_price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    purchase_price = Column(Float, nullable=False)
    tax_percentage = Column(Float, nullable=False)
    tax_amount = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)

    bill = relationship("Bill", back_populates="items")
