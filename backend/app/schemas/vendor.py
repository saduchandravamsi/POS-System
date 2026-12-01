
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class VendorCreate(BaseModel):
    firm_name: str = Field(min_length=1, max_length=150)
    contact_person: str | None = Field(default=None, max_length=100)
    phone: str = Field(min_length=1, max_length=20)
    alternate_phone: str | None = Field(default=None, max_length=20)
    address: str | None = Field(default=None, max_length=500)
    gst_number: str | None = Field(default=None, max_length=20)


class VendorUpdate(BaseModel):
    firm_name: str | None = Field(default=None, min_length=1, max_length=150)
    contact_person: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, min_length=1, max_length=20)
    alternate_phone: str | None = Field(default=None, max_length=20)
    address: str | None = Field(default=None, max_length=500)
    gst_number: str | None = Field(default=None, max_length=20)


class VendorResponse(BaseModel):
    vendor_id: int
    vendor_code: str
    firm_name: str
    contact_person: str | None
    phone: str
    alternate_phone: str | None
    address: str | None
    gst_number: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
