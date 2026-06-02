from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from api.app.config import Settings, get_settings
from api.app.db.repository import UserRepository


@dataclass(frozen=True)
class CurrentUser:
    id: str
    clerk_user_id: str
    email: str
    stripe_customer_id: str | None
    plan: str
    subscription_status: str
    monthly_doc_limit: int
    monthly_chars_limit: int
    monthly_chars_used: int


bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    x_clerk_user_id: Annotated[str | None, Header()] = None,
    x_user_email: Annotated[str | None, Header()] = None,
    settings: Annotated[Settings, Depends(get_settings)] = None,
) -> CurrentUser:
    clerk_user_id, email = _extract_identity(credentials, x_clerk_user_id, x_user_email, settings)
    user = UserRepository(settings.sqlite_path).upsert_from_clerk(
        clerk_user_id=clerk_user_id,
        email=email,
        free_monthly_doc_limit=settings.free_monthly_doc_limit,
        free_monthly_chars_limit=settings.free_monthly_chars_limit,
    )
    return CurrentUser(
        id=user["id"],
        clerk_user_id=user["clerk_user_id"],
        email=user["email"],
        stripe_customer_id=user["stripe_customer_id"],
        plan=user["plan"],
        subscription_status=user["subscription_status"],
        monthly_doc_limit=user["monthly_doc_limit"],
        monthly_chars_limit=user["monthly_chars_limit"],
        monthly_chars_used=user["monthly_chars_used"],
    )


def _extract_identity(
    credentials: HTTPAuthorizationCredentials | None,
    x_clerk_user_id: str | None,
    x_user_email: str | None,
    settings: Settings,
) -> tuple[str, str]:
    if settings.clerk_jwks_url:
        return _verify_clerk_jwt(credentials, settings)

    if settings.dev_auth_enabled:
        return (
            x_clerk_user_id or "dev_user_reading_shower",
            x_user_email or "dev@reading-shower.local",
        )

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication is required",
    )


def _verify_clerk_jwt(
    credentials: HTTPAuthorizationCredentials | None,
    settings: Settings,
) -> tuple[str, str]:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token",
        )

    try:
        import jwt
        from jwt import PyJWKClient

        jwks_client = PyJWKClient(settings.clerk_jwks_url)
        signing_key = jwks_client.get_signing_key_from_jwt(credentials.credentials)
        payload = jwt.decode(
            credentials.credentials,
            signing_key.key,
            algorithms=["RS256"],
            issuer=settings.clerk_issuer,
            options={"verify_aud": False},
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Clerk token",
        ) from exc

    clerk_user_id = payload.get("sub")
    email = (
        payload.get("email")
        or payload.get("primary_email_address")
        or payload.get("azp")
        or f"{clerk_user_id}@clerk.local"
    )
    if not clerk_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Clerk token subject",
        )
    return clerk_user_id, email
