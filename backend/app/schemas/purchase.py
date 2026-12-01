
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime

from app.core.security import verify_pos_pin
from app.services.audit import record_audit
from app.models.inventory import InventoryMovement

class PurchaseInvoiceCreate(BaseModel):
    vendor_id: int
    invoice_number: str = Field(min_length=1, max_length=100)
    invoice_date: date


class PurchaseItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)
    purchase_cost: Decimal = Field(ge=0)
    gst_percent: Decimal = Field(default=Decimal("0.00"), ge=0, le=100)
    margin_percent: Decimal | None = Field(default=None, ge=0)
    approved_selling_price: Decimal | None = Field(default=None, ge=0)


class PurchaseItemUpdate(BaseModel):
    quantity: int | None = Field(default=None, gt=0)
    purchase_cost: Decimal | None = Field(default=None, ge=0)
    gst_percent: Decimal | None = Field(default=None, ge=0, le=100)
    margin_percent: Decimal | None = Field(default=None, ge=0)
    approved_selling_price: Decimal | None = Field(default=None, ge=0)


class PurchaseItemResponse(BaseModel):
    purchase_item_id: int
    product_id: int
    quantity: int
    purchase_cost: Decimal
    gst_percent: Decimal
    gst_amount: Decimal
    line_total: Decimal
    margin_percent: Decimal | None
    suggested_selling_price: Decimal | None
    approved_selling_price: Decimal | None

    model_config = ConfigDict(from_attributes=True)


class PurchaseInvoiceResponse(BaseModel):
    purchase_id: int
    vendor_id: int
    invoice_number: str
    invoice_date: date
    entry_date: datetime
    status: str
    subtotal: Decimal
    gst_amount: Decimal
    total_amount: Decimal
    items: list[PurchaseItemResponse]

    model_config = ConfigDict(from_attributes=True)

