
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class InventoryResponse(BaseModel):
    product_id: int
    product_code: str
    product_name: str
    barcode_value: str
    current_selling_price: Decimal
    gst_percent: Decimal
    available_quantity: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
