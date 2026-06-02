from typing import Literal

from pydantic import BaseModel, Field


class DocumentCreate(BaseModel):
    source_type: Literal["url", "text", "markdown"] = "text"
    title: str | None = None
    url: str | None = Field(default=None, min_length=1)
    text: str | None = Field(default=None, min_length=1)
    markdown: str | None = Field(default=None, min_length=1)


class DocumentCreateResponse(BaseModel):
    document_id: str
    status: str
    rsvp: dict


class DocumentSummary(BaseModel):
    document_id: str
    title: str | None
    source_type: str
    status: str
    char_count: int
    estimated_seconds: int | None
    created_at: str
    updated_at: str


class DocumentListResponse(BaseModel):
    items: list[DocumentSummary]


class DocumentDetailResponse(DocumentSummary):
    rsvp_available: bool
