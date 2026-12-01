
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class BarcodeLabelJob(Base):
    __tablename__ = "barcode_label_jobs"

    label_job_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(
        Integer, ForeignKey("products.product_id"), nullable=False
    )

    barcode_value = Column(String(100), nullable=False)
    print_quantity = Column(Integer, nullable=False)
    label_width_mm = Column(Integer, nullable=False, default=50)
    label_height_mm = Column(Integer, nullable=False, default=20)

    status = Column(String(20), nullable=False, default="pending")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    printed_at = Column(DateTime, nullable=True)

    product = relationship("Product", back_populates="barcode_jobs")
