from typing import Literal

from pydantic import BaseModel


class CheckoutCreate(BaseModel):
    plan: Literal["pro"] = "pro"


class BillingSessionResponse(BaseModel):
    url: str
