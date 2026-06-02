from pydantic import BaseModel


class UsageResponse(BaseModel):
    plan: str
    monthly_chars_limit: int
    monthly_chars_used: int
    monthly_doc_limit: int
    monthly_docs_used: int
    single_doc_char_limit: int
