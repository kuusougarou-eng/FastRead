from fastapi import HTTPException, Request, status

from api.app.auth.clerk import CurrentUser
from api.app.config import get_settings
from api.app.db.repository import UserRepository


class BillingService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.users = UserRepository(self.settings.sqlite_path)

    def create_checkout_session(self, current_user: CurrentUser, plan: str) -> dict:
        stripe = self._stripe()
        if plan != "pro":
            raise HTTPException(status_code=400, detail="unsupported plan")
        if not self.settings.stripe_price_id_pro:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="STRIPE_PRICE_ID_PRO is not configured",
            )

        customer_id = self._ensure_customer(stripe, current_user)
        session = stripe.checkout.Session.create(
            mode="subscription",
            customer=customer_id,
            line_items=[{"price": self.settings.stripe_price_id_pro, "quantity": 1}],
            success_url=f"{self.settings.app_url}/app/billing?checkout=success",
            cancel_url=f"{self.settings.app_url}/app/billing?checkout=cancelled",
            metadata={"user_id": current_user.id, "plan": plan},
        )
        return {"url": session.url}

    def create_portal_session(self, current_user: CurrentUser) -> dict:
        stripe = self._stripe()
        customer_id = self._ensure_customer(stripe, current_user)
        session = stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=f"{self.settings.app_url}/app/billing",
        )
        return {"url": session.url}

    async def handle_webhook(self, request: Request) -> dict:
        stripe = self._stripe()
        payload = await request.body()
        signature = request.headers.get("stripe-signature")
        if not self.settings.stripe_webhook_secret:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="STRIPE_WEBHOOK_SECRET is not configured",
            )
        try:
            event = stripe.Webhook.construct_event(
                payload=payload,
                sig_header=signature,
                secret=self.settings.stripe_webhook_secret,
            )
        except Exception as exc:
            raise HTTPException(status_code=400, detail="invalid stripe webhook") from exc

        event_type = event["type"]
        data = event["data"]["object"]
        if event_type in {
            "checkout.session.completed",
            "customer.subscription.created",
            "customer.subscription.updated",
        }:
            customer_id = data.get("customer")
            if customer_id:
                self.users.update_subscription_plan(
                    stripe_customer_id=customer_id,
                    plan="pro",
                    subscription_status=data.get("status", "active"),
                    monthly_doc_limit=self.settings.pro_monthly_doc_limit,
                    monthly_chars_limit=self.settings.pro_monthly_chars_limit,
                )
        elif event_type == "customer.subscription.deleted":
            customer_id = data.get("customer")
            if customer_id:
                self.users.update_subscription_plan(
                    stripe_customer_id=customer_id,
                    plan="free",
                    subscription_status="inactive",
                    monthly_doc_limit=self.settings.free_monthly_doc_limit,
                    monthly_chars_limit=self.settings.free_monthly_chars_limit,
                )

        return {"received": True}

    def _ensure_customer(self, stripe, current_user: CurrentUser) -> str:
        if getattr(current_user, "stripe_customer_id", None):
            return current_user.stripe_customer_id
        customer = stripe.Customer.create(email=current_user.email, metadata={"user_id": current_user.id})
        self.users.set_stripe_customer_id(current_user.id, customer.id)
        return customer.id

    def _stripe(self):
        if not self.settings.stripe_secret_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="STRIPE_SECRET_KEY is not configured",
            )
        try:
            import stripe
        except ImportError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="stripe package is not installed",
            ) from exc
        stripe.api_key = self.settings.stripe_secret_key
        return stripe
