from typing import Annotated

from fastapi import APIRouter, Depends

from api.app.auth.clerk import CurrentUser, get_current_user
from api.app.schemas.account import AccountResponse

router = APIRouter(prefix="/api/account", tags=["account"])


@router.get("/me", response_model=AccountResponse)
async def get_me(current_user: Annotated[CurrentUser, Depends(get_current_user)]) -> CurrentUser:
    return current_user
