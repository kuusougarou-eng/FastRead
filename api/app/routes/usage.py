from typing import Annotated

from fastapi import APIRouter, Depends

from api.app.auth.clerk import CurrentUser, get_current_user
from api.app.schemas.usage import UsageResponse
from api.app.services.usage_service import UsageService

router = APIRouter(prefix="/api/usage", tags=["usage"])
service = UsageService()


@router.get("", response_model=UsageResponse)
async def get_usage(current_user: Annotated[CurrentUser, Depends(get_current_user)]) -> dict:
    return service.get_usage(current_user)
