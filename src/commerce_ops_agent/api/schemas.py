
from __future__ import annotations

from pydantic import BaseModel, Field


class AnalyzeCustomerRequest(BaseModel):
    customer_id: str = Field(examples=["C-1003"])
    query: str = Field(examples=["Customer C-1003 requested another refund. Check risk and suggest next action."])


class RefundRequestEvent(BaseModel):
    customer_id: str
    order_id: str
    reason: str
