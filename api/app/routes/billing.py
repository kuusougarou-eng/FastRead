from typing import Annotated

from fastapi import APIRouter, Depends, Request

from api.app.auth.clerk import CurrentUser, get_current_user
from api.app.schemas.billing import BillingSessionResponse, CheckoutCreate
from api.app.services.billing_service import BillingService

router = APIRouter(prefix="/api/billing", tags=["billing"])
service = BillingService()


@router.post("/checkout", response_model=BillingSessionResponse)
async def create_checkout_session(
    payload: CheckoutCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> dict:
    return service.create_checkout_session(current_user, payload.plan)


@router.post("/portal", response_model=BillingSessionResponse)
async def create_portal_session(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> dict:
    return service.create_portal_session(current_user)


@router.post("/webhook")
async def stripe_webhook(request: Request) -> dict:
    return await service.handle_webhook(request)
