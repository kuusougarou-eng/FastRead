from fastapi import HTTPException, status

from api.app.auth.clerk import CurrentUser
from api.app.config import get_settings
from api.app.db.repository import DocumentRepository, UserRepository


class UsageService:
    def __init__(self) -> None:
        settings = get_settings()
        self.settings = settings
        self.documents = DocumentRepository(settings.sqlite_path)
        self.users = UserRepository(settings.sqlite_path)

    def get_usage(self, current_user: CurrentUser) -> dict:
        usage = self.documents.usage_for_user(current_user.id)
        monthly_chars_used = int(usage["monthly_chars_used"])
        self.users.update_monthly_chars_used(current_user.id, monthly_chars_used)
        return {
            "plan": current_user.plan,
            "monthly_chars_limit": current_user.monthly_chars_limit,
            "monthly_chars_used": monthly_chars_used,
            "monthly_doc_limit": current_user.monthly_doc_limit,
            "monthly_docs_used": int(usage["monthly_docs_used"]),
            "single_doc_char_limit": self._single_doc_char_limit(current_user.plan),
        }

    def assert_can_create_document(self, current_user: CurrentUser, incoming_chars: int) -> None:
        usage = self.get_usage(current_user)
        single_doc_char_limit = usage["single_doc_char_limit"]
        if incoming_chars > single_doc_char_limit:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "error_code": "limit_exceeded",
                    "message": "現在のプランの1文書あたり文字数上限を超えています。",
                },
            )
        if usage["monthly_docs_used"] >= usage["monthly_doc_limit"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "error_code": "limit_exceeded",
                    "message": "現在のプランの月間文書数上限を超えています。",
                },
            )
        if usage["monthly_chars_used"] + incoming_chars > usage["monthly_chars_limit"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "error_code": "limit_exceeded",
                    "message": "現在のプランの月間文字数上限を超えています。",
                },
            )

    def _single_doc_char_limit(self, plan: str) -> int:
        if plan == "pro":
            return self.settings.pro_single_doc_char_limit
        return self.settings.free_single_doc_char_limit
