from pydantic import BaseModel


class AccountResponse(BaseModel):
    id: str
    clerk_user_id: str
    email: str
    stripe_customer_id: str | None
    plan: str
    subscription_status: str
    monthly_doc_limit: int
    monthly_chars_limit: int
    monthly_chars_used: int
