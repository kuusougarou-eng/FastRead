from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from api.app.auth.clerk import CurrentUser, get_current_user
from api.app.schemas.documents import (
    DocumentCreate,
    DocumentCreateResponse,
    DocumentDetailResponse,
    DocumentListResponse,
)
from api.app.services.document_service import DocumentService
from api.app.services.usage_service import UsageService

router = APIRouter(prefix="/api/documents", tags=["documents"])
service = DocumentService()
usage_service = UsageService()


@router.post("", response_model=DocumentCreateResponse)
async def create_document(
    payload: DocumentCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> dict:
    if payload.source_type == "url":
        body = payload.url
    elif payload.source_type == "markdown":
        body = payload.markdown
    else:
        body = payload.text
    if not body:
        raise HTTPException(status_code=400, detail="url, text, or markdown is required")
    usage_service.assert_can_create_document(current_user, len(body))
    try:
        return await service.create_sync_rsvp(current_user, payload.source_type, payload.title, body)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> dict:
    items = [_to_summary(row) for row in service.list_documents(current_user)]
    return {"items": items}


@router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_document(
    document_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> dict:
    row = service.get_document(current_user, document_id)
    if row is None:
        raise HTTPException(status_code=404, detail="document not found")
    return {**_to_summary(row), "rsvp_available": bool(row.get("rsvp_json"))}


@router.get("/{document_id}/rsvp")
async def get_document_rsvp(
    document_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> dict:
    rsvp = service.get_rsvp(current_user, document_id)
    if rsvp is None:
        raise HTTPException(status_code=404, detail="rsvp not found")
    return rsvp


def _to_summary(row: dict) -> dict:
    return {
        "document_id": row["id"],
        "title": row["title"],
        "source_type": row["source_type"],
        "status": row["status"],
        "char_count": row["char_count"],
        "estimated_seconds": row["estimated_seconds"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }
