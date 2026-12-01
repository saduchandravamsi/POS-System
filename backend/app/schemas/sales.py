
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


DiscountType = Literal["percentage", "fixed"]


class SalesBillCreate(BaseModel):
    customer_id: int | None = None


class SalesItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(default=1, gt=0)
    discount_type: DiscountType = "fixed"
    discount_value: Decimal = Field(default=Decimal("0.00"), ge=0)


class SalesItemUpdate(BaseModel):
    quantity: int | None = Field(default=None, gt=0)
    discount_type: DiscountType | None = None
    discount_value: Decimal | None = Field(default=None, ge=0)


class BillDiscountUpdate(BaseModel):
    discount_type: DiscountType
    discount_value: Decimal = Field(ge=0)


class PaymentEntry(BaseModel):
    payment_method: Literal["cash", "upi", "card", "net_banking"]
    amount: Decimal = Field(gt=0)


class BillFinalizeRequest(BaseModel):
    payments: list[PaymentEntry] = Field(min_length=1)


class BillCancelRequest(BaseModel):
    reason: Literal[
        "wrong_billing",
        "duplicate_bill",
        "incorrect_amount",
        "other"
    ]
    explanation: str | None = None
    pin: str


class SalesItemResponse(BaseModel):
    sales_item_id: int
    product_id: int
    product_name_snapshot: str
    product_code_snapshot: str
    quantity: int
    unit_selling_price: Decimal
    gst_percent: Decimal
    discount_amount: Decimal
    taxable_amount: Decimal
    gst_amount: Decimal
    line_total: Decimal

    model_config = ConfigDict(from_attributes=True)


class BillPaymentResponse(BaseModel):
    payment_id: int
    payment_method: str
    amount: Decimal

    model_config = ConfigDict(from_attributes=True)


class SalesBillResponse(BaseModel):
    bill_id: int
    bill_number: str | None
    customer_id: int | None
    bill_date: datetime
    status: str
    subtotal: Decimal
    item_discount: Decimal
    bill_discount: Decimal
    taxable_amount: Decimal
    gst_amount: Decimal
    round_off: Decimal
    total_amount: Decimal
    items: list[SalesItemResponse]
    payments: list[BillPaymentResponse]

    model_config = ConfigDict(from_attributes=True)
