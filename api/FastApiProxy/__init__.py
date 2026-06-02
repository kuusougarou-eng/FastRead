import json
import os
import sys

import azure.functions as func

if "worker" in sys.modules and not hasattr(sys.modules["worker"], "__path__"):
    del sys.modules["worker"]


async def main(req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    if req.method == "OPTIONS":
        return _json({}, status_code=204)

    route = (req.route_params.get("route") or "").strip("/")
    method = req.method.upper()

    try:
        if method == "GET" and route == "health":
            return _json({"status": "ok"})

        user = _current_user(req)

        if method == "GET" and route == "api/account/me":
            return _json(user)

        if method == "GET" and route == "api/usage":
            return _json(_usage(user))

        if method == "GET" and route == "api/documents":
            from api.app.config import get_settings
            from api.app.db.repository import DocumentRepository

            docs = DocumentRepository(get_settings().sqlite_path).list_for_user(user["id"])
            return _json({"items": [_summary(row) for row in docs]})

        if method == "POST" and route == "api/documents":
            payload = req.get_json()
            return _json(await _create_document(user, payload))

        if method == "GET" and route.startswith("api/documents/"):
            parts = route.split("/")
            if len(parts) >= 3:
                document_id = parts[2]
                from api.app.config import get_settings
                from api.app.db.repository import DocumentRepository

                repo = DocumentRepository(get_settings().sqlite_path)
                row = repo.get_for_user(user["id"], document_id)
                if row is None:
                    return _json({"detail": "document not found"}, status_code=404)
                if len(parts) == 4 and parts[3] == "rsvp":
                    rsvp = repo.decode_rsvp(row)
                    return _json(rsvp or {"detail": "rsvp not found"}, status_code=200 if rsvp else 404)
                return _json({**_summary(row), "rsvp_available": bool(row.get("rsvp_json"))})

        return _json({"detail": "not found"}, status_code=404)
    except ValueError as exc:
        return _json({"detail": str(exc)}, status_code=400)
    except Exception as exc:
        return _json({"detail": "internal server error", "message": str(exc)}, status_code=500)


async def _create_document(user: dict, payload: dict) -> dict:
    if "worker" in sys.modules and not hasattr(sys.modules["worker"], "__path__"):
        del sys.modules["worker"]

    from api.app.config import get_settings
    from api.app.db.repository import DocumentRepository
    from reading_shower_worker.app.builders.rsvp_builder import RSVPBuilder
    from reading_shower_worker.app.cleaners.azure_openai_cleaner import AzureOpenAICleaner
    from reading_shower_worker.app.crackers.markdown_cracker import MarkdownCracker
    from reading_shower_worker.app.crackers.text_cracker import TextCracker
    from reading_shower_worker.app.crackers.url_cracker import UrlCracker
    from reading_shower_worker.app.segmenters.japanese_segmenter import JapaneseSegmenter

    source_type = payload.get("source_type")
    body = payload.get("url") if source_type == "url" else payload.get("markdown") if source_type == "markdown" else payload.get("text")
    if not body:
        raise ValueError("url, text, or markdown is required")

    cracker = UrlCracker() if source_type == "url" else MarkdownCracker() if source_type == "markdown" else TextCracker()
    cracked = await cracker.crack(body)
    cleaned = await AzureOpenAICleaner().clean(cracked)
    segments = JapaneseSegmenter().segment(cleaned)
    title = payload.get("title") or cracked.title or "Untitled Document"
    rsvp = RSVPBuilder().build("pending", title, source_type or "text", segments)
    repo = DocumentRepository(get_settings().sqlite_path)
    document_id = repo.create_processed(
        user_id=user["id"],
        source_type=source_type or "text",
        title=title,
        char_count=cracked.char_count,
        estimated_seconds=sum(segment.ms for segment in segments) // 1000,
        rsvp=rsvp,
    )
    rsvp["document_id"] = document_id
    repo.update_rsvp(user["id"], document_id, rsvp)
    return {"document_id": document_id, "status": "processed", "rsvp": rsvp}


def _current_user(req: func.HttpRequest) -> dict:
    from api.app.config import get_settings
    from api.app.db.repository import UserRepository

    settings = get_settings()
    clerk_user_id = req.headers.get("x-clerk-user-id") or "dev_user_reading_shower"
    email = req.headers.get("x-user-email") or "dev@reading-shower.local"
    return UserRepository(settings.sqlite_path).upsert_from_clerk(
        clerk_user_id=clerk_user_id,
        email=email,
        free_monthly_doc_limit=settings.free_monthly_doc_limit,
        free_monthly_chars_limit=settings.free_monthly_chars_limit,
    )


def _usage(user: dict) -> dict:
    from api.app.config import get_settings
    from api.app.db.repository import DocumentRepository

    usage = DocumentRepository(get_settings().sqlite_path).usage_for_user(user["id"])
    return {
        "plan": user["plan"],
        "monthly_chars_limit": user["monthly_chars_limit"],
        "monthly_chars_used": usage["monthly_chars_used"],
        "monthly_doc_limit": user["monthly_doc_limit"],
        "monthly_docs_used": usage["monthly_docs_used"],
        "single_doc_char_limit": int(os.getenv("FREE_SINGLE_DOC_CHAR_LIMIT", "10000")),
    }


def _summary(row: dict) -> dict:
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


def _json(payload: dict, status_code: int = 200) -> func.HttpResponse:
    return func.HttpResponse(
        body=json.dumps(payload, ensure_ascii=False),
        status_code=status_code,
        mimetype="application/json",
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "authorization,content-type,x-clerk-user-id,x-user-email",
            "Access-Control-Allow-Methods": "GET,POST,PUT,PATCH,DELETE,OPTIONS",
        },
    )
