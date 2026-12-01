
from pydantic import BaseModel, Field


class PurchaseCancelRequest(BaseModel):
    pin: str = Field(min_length=4)
    reason: str = Field(min_length=3, max_length=300)
