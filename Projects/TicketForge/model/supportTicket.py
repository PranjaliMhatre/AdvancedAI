from pydantic import BaseModel
from pydantic import ValidationError
from pydantic import Field
from pydantic import field_validator
from typing import Literal
from model.customer import Customer

class SupportTicket(BaseModel):
    # Only these exact strings exist -> the model cannot invent a category
    category: Literal["billing", "shipping", "technical", "account", "other"]
    urgency: Literal["low", "medium", "high"]
    # Money is bounded -> the 100x decimal slip can't get through
    refund_amount: float = Field(ge=0, le=500)
    order_id: str = Field(description="The 5-digit Copperleaf order number")
    summary: str
    customer: Customer

    @field_validator("order_id")
    @classmethod
    def must_be_5_digits(cls, v):
        if not (v.isdigit() and len(v) == 5):
            raise ValueError(f"order_id must be exactly 5 digits, got {v!r}")
        return v                                 

