from fastapi.testclient import TestClient
from uuid import uuid4

from api.app.main import app


def auth_headers(prefix: str = "user") -> dict[str, str]:
    suffix = uuid4().hex
    return {
        "X-Clerk-User-Id": f"{prefix}_{suffix}",
        "X-User-Email": f"{prefix}_{suffix}@example.com",
    }


def test_health_endpoint() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_account_me_upserts_dev_user() -> None:
    client = TestClient(app)
    headers = auth_headers("account")

    response = client.get(
        "/api/account/me",
        headers=headers,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["clerk_user_id"] == headers["X-Clerk-User-Id"]
    assert payload["email"] == headers["X-User-Email"]
    assert payload["plan"] == "free"


def test_create_text_document_returns_processed_rsvp() -> None:
    client = TestClient(app)
    headers = auth_headers("docs")

    response = client.post(
        "/api/documents",
        headers=headers,
        json={
            "source_type": "text",
            "title": "社内資料",
            "text": "売上高は前年比12%増加。一方で営業利益率は低下しました。",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "processed"
    assert payload["rsvp"]["title"] == "社内資料"
    assert payload["rsvp"]["source_type"] == "text"
    assert payload["rsvp"]["segments"]
    assert any("number" in segment["flags"] for segment in payload["rsvp"]["segments"])

    list_response = client.get(
        "/api/documents",
        headers=headers,
    )
    assert list_response.status_code == 200
    assert any(item["document_id"] == payload["document_id"] for item in list_response.json()["items"])

    detail_response = client.get(
        f"/api/documents/{payload['document_id']}",
        headers=headers,
    )
    assert detail_response.status_code == 200
    assert detail_response.json()["rsvp_available"] is True

    rsvp_response = client.get(
        f"/api/documents/{payload['document_id']}/rsvp",
        headers=headers,
    )
    assert rsvp_response.status_code == 200
    assert rsvp_response.json()["document_id"] == payload["document_id"]


def test_user_cannot_access_other_users_document() -> None:
    client = TestClient(app)
    owner_headers = auth_headers("owner")
    other_headers = auth_headers("other")

    response = client.post(
        "/api/documents",
        headers=owner_headers,
        json={"source_type": "text", "title": "private", "text": "共有しない文書です。"},
    )
    document_id = response.json()["document_id"]

    forbidden = client.get(
        f"/api/documents/{document_id}/rsvp",
        headers=other_headers,
    )

    assert forbidden.status_code == 404


def test_create_document_requires_body() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/documents",
        headers=auth_headers("empty"),
        json={"source_type": "text", "title": "empty"},
    )

    assert response.status_code == 400


def test_create_url_document_requires_url() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/documents",
        headers=auth_headers("url-empty"),
        json={"source_type": "url", "title": "empty url"},
    )

    assert response.status_code == 400


def test_usage_endpoint_reports_created_document() -> None:
    client = TestClient(app)
    headers = auth_headers("usage")

    response = client.post(
        "/api/documents",
        headers=headers,
        json={"source_type": "text", "title": "usage", "text": "12345"},
    )
    assert response.status_code == 200

    usage = client.get("/api/usage", headers=headers)

    assert usage.status_code == 200
    payload = usage.json()
    assert payload["plan"] == "free"
    assert payload["monthly_docs_used"] == 1
    assert payload["monthly_chars_used"] >= 5


def test_single_document_limit_is_enforced() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/documents",
        headers=auth_headers("limit"),
        json={"source_type": "text", "title": "too long", "text": "あ" * 10001},
    )

    assert response.status_code == 403
    assert response.json()["detail"]["error_code"] == "limit_exceeded"


def test_billing_checkout_reports_missing_stripe_config() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/billing/checkout",
        headers=auth_headers("billing"),
        json={"plan": "pro"},
    )

    assert response.status_code == 503
    assert "STRIPE_SECRET_KEY" in response.json()["detail"]
