
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint, Column, Date, DateTime, ForeignKey,
    Integer, Numeric, String, Text, UniqueConstraint
)
from sqlalchemy.orm import relationship

from app.database import Base


class PurchaseInvoice(Base):
    __tablename__ = "purchase_invoices"

    __table_args__ = (
        UniqueConstraint(
            "vendor_id", "invoice_number",
            name="uq_vendor_invoice_number"
        ),
    )

    purchase_id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(
        Integer, ForeignKey("vendors.vendor_id"), nullable=False
    )

    invoice_number = Column(String(100), nullable=False)
    invoice_date = Column(Date, nullable=False)
    entry_date = Column(DateTime, nullable=False, default=datetime.utcnow)

    status = Column(String(20), nullable=False, default="draft")
    subtotal = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    gst_amount = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    total_amount = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))

    confirmed_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    cancellation_reason = Column(Text, nullable=True)

    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime, nullable=False,
        default=datetime.utcnow, onupdate=datetime.utcnow
    )

    vendor = relationship("Vendor", back_populates="purchase_invoices")
    items = relationship("PurchaseItem", back_populates="purchase_invoice")


class PurchaseItem(Base):
    __tablename__ = "purchase_items"

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_purchase_quantity_positive"),
        CheckConstraint(
            "purchase_cost >= 0", name="ck_purchase_cost_nonnegative"
        ),
    )

    purchase_item_id = Column(Integer, primary_key=True, index=True)
    purchase_id = Column(
        Integer, ForeignKey("purchase_invoices.purchase_id"), nullable=False
    )
    product_id = Column(
        Integer, ForeignKey("products.product_id"), nullable=False
    )

    quantity = Column(Integer, nullable=False)
    purchase_cost = Column(Numeric(12, 2), nullable=False)
    gst_percent = Column(Numeric(5, 2), nullable=False, default=Decimal("0.00"))
    gst_amount = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    line_total = Column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))

    margin_percent = Column(Numeric(7, 2), nullable=True)
    suggested_selling_price = Column(Numeric(12, 2), nullable=True)
    approved_selling_price = Column(Numeric(12, 2), nullable=True)

    purchase_invoice = relationship(
        "PurchaseInvoice", back_populates="items"
    )
    product = relationship("Product", back_populates="purchase_items")
