
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


class SalesBill(Base):
    __tablename__ = "sales_bills"

    bill_id = Column(Integer, primary_key=True, index=True)
    bill_number = Column(
        String(30), unique=True, nullable=True, index=True
    )

    customer_id = Column(
        Integer, ForeignKey("customers.customer_id"), nullable=True
    )

    bill_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    status = Column(String(20), nullable=False, default="draft")

    subtotal = Column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    item_discount = Column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    bill_discount = Column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    taxable_amount = Column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    gst_amount = Column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    round_off = Column(
        Numeric(8, 2), nullable=False, default=Decimal("0.00")
    )
    total_amount = Column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )

    cancellation_reason = Column(Text, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="sales_bills")
    items = relationship(
        "SalesItem",
        back_populates="sales_bill",
        cascade="all, delete-orphan"
    )
    payments = relationship(
        "BillPayment",
        back_populates="sales_bill",
        cascade="all, delete-orphan"
    )


class SalesItem(Base):
    __tablename__ = "sales_items"

    __table_args__ = (
        CheckConstraint(
            "quantity > 0", name="ck_sales_quantity_positive"
        ),
    )

    sales_item_id = Column(Integer, primary_key=True, index=True)

    bill_id = Column(
        Integer, ForeignKey("sales_bills.bill_id"), nullable=False
    )
    product_id = Column(
        Integer, ForeignKey("products.product_id"), nullable=False
    )

    product_name_snapshot = Column(String(200), nullable=False)
    product_code_snapshot = Column(String(30), nullable=False)

    quantity = Column(Integer, nullable=False)
    unit_selling_price = Column(Numeric(12, 2), nullable=False)

    gst_percent = Column(
        Numeric(5, 2), nullable=False, default=Decimal("0.00")
    )
    discount_amount = Column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    taxable_amount = Column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    gst_amount = Column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    line_total = Column(Numeric(12, 2), nullable=False)

    sales_bill = relationship("SalesBill", back_populates="items")
    product = relationship("Product", back_populates="sales_items")


class BillPayment(Base):
    __tablename__ = "bill_payments"

    __table_args__ = (
        CheckConstraint(
            "amount > 0", name="ck_payment_amount_positive"
        ),
    )

    payment_id = Column(Integer, primary_key=True, index=True)

    bill_id = Column(
        Integer, ForeignKey("sales_bills.bill_id"), nullable=False
    )

    payment_method = Column(String(30), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    sales_bill = relationship("SalesBill", back_populates="payments")
