
from datetime import datetime

from sqlalchemy import (
    CheckConstraint, Column, DateTime, ForeignKey, Integer, String
)
from sqlalchemy.orm import relationship

from app.database import Base


class InventoryMovement(Base):
    __tablename__ = "inventory_movements"

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_movement_quantity_positive"),
    )

    movement_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(
        Integer, ForeignKey("products.product_id"), nullable=False
    )

    # PURCHASE_IN / SALE_OUT / PURCHASE_CANCEL / SALE_CANCEL
    movement_type = Column(String(30), nullable=False)
    quantity = Column(Integer, nullable=False)

    purchase_id = Column(
        Integer, ForeignKey("purchase_invoices.purchase_id"), nullable=True
    )
    bill_id = Column(
        Integer, ForeignKey("sales_bills.bill_id"), nullable=True
    )

    reference_note = Column(String(250), nullable=True)
    movement_date = Column(DateTime, nullable=False, default=datetime.utcnow)

    product = relationship(
        "Product", back_populates="inventory_movements"
    )
