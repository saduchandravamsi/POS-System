
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BarcodeLabelCreate(BaseModel):
    product_id: int
    print_quantity: int = Field(gt=0, le=1000)


class BarcodeLabelResponse(BaseModel):
    label_job_id: int
    product_id: int
    barcode_value: str
    print_quantity: int
    label_width_mm: int
    label_height_mm: int
    status: str
    created_at: datetime
    printed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
