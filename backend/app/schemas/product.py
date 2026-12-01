
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    product_name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    category: str | None = Field(default=None, max_length=100)
    hsn_code: str | None = Field(default=None, max_length=20)
    gst_percent: Decimal = Field(default=Decimal("0.00"), ge=0, le=100)
    current_selling_price: Decimal = Field(
        default=Decimal("0.00"), ge=0
    )


class ProductUpdate(BaseModel):
    product_name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    category: str | None = Field(default=None, max_length=100)
    hsn_code: str | None = Field(default=None, max_length=20)
    gst_percent: Decimal | None = Field(default=None, ge=0, le=100)
    current_selling_price: Decimal | None = Field(default=None, ge=0)


class ProductResponse(BaseModel):
    product_id: int
    product_code: str
    product_name: str
    description: str | None
    category: str | None
    hsn_code: str | None
    gst_percent: Decimal
    current_purchase_cost: Decimal
    current_selling_price: Decimal
    barcode_value: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
