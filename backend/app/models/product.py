
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean, Column, DateTime, Integer, Numeric, String, Text
)
from sqlalchemy.orm import relationship

from app.database import Base


class Product(Base):
    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True, index=True)
    product_code = Column(String(30), unique=True, nullable=False, index=True)

    product_name = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)

    hsn_code = Column(String(20), nullable=True)
    gst_percent = Column(Numeric(5, 2), nullable=False, default=Decimal("0.00"))

    current_purchase_cost = Column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )
    current_selling_price = Column(
        Numeric(12, 2), nullable=False, default=Decimal("0.00")
    )

    # Code 128 barcode represents the stable product code.
    barcode_value = Column(String(100), unique=True, nullable=False, index=True)

    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime, nullable=False,
        default=datetime.utcnow, onupdate=datetime.utcnow
    )

    purchase_items = relationship("PurchaseItem", back_populates="product")
    sales_items = relationship("SalesItem", back_populates="product")
    inventory_movements = relationship(
        "InventoryMovement", back_populates="product"
    )
    barcode_jobs = relationship(
        "BarcodeLabelJob", back_populates="product"
    )
