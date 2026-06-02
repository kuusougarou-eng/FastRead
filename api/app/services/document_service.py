from api.app.auth.clerk import CurrentUser
from api.app.config import get_settings
from api.app.db.repository import DocumentRepository
from worker.app.builders.rsvp_builder import RSVPBuilder
from worker.app.cleaners.azure_openai_cleaner import AzureOpenAICleaner
from worker.app.crackers.markdown_cracker import MarkdownCracker
from worker.app.crackers.text_cracker import TextCracker
from worker.app.crackers.url_cracker import UrlCracker
from worker.app.segmenters.japanese_segmenter import JapaneseSegmenter


class DocumentService:
    def __init__(self) -> None:
        self.segmenter = JapaneseSegmenter()
        self.builder = RSVPBuilder()
        self.cleaner = AzureOpenAICleaner()
        settings = get_settings()
        self.documents = DocumentRepository(settings.sqlite_path)

    async def create_sync_rsvp(
        self,
        current_user: CurrentUser,
        source_type: str,
        title: str | None,
        body: str,
    ) -> dict:
        cracker = self._cracker_for(source_type)
        cracked = await cracker.crack(body)
        cleaned_text = await self.cleaner.clean(cracked)
        segments = self.segmenter.segment(cleaned_text)
        resolved_title = title or cracked.title or "Untitled Document"
        estimated_seconds = sum(segment.ms for segment in segments) // 1000
        provisional_id = "pending"
        rsvp = self.builder.build(
            document_id=provisional_id,
            title=resolved_title,
            source_type=source_type,
            segments=segments,
        )
        document_id = self.documents.create_processed(
            user_id=current_user.id,
            source_type=source_type,
            title=resolved_title,
            char_count=cracked.char_count,
            estimated_seconds=estimated_seconds,
            rsvp={**rsvp, "document_id": provisional_id},
        )
        rsvp["document_id"] = document_id
        self.documents.update_rsvp(current_user.id, document_id, rsvp)
        return {"document_id": document_id, "status": "processed", "rsvp": rsvp}

    @staticmethod
    def _cracker_for(source_type: str):
        if source_type == "url":
            return UrlCracker()
        if source_type == "markdown":
            return MarkdownCracker()
        return TextCracker()

    def list_documents(self, current_user: CurrentUser) -> list[dict]:
        return self.documents.list_for_user(current_user.id)

    def get_document(self, current_user: CurrentUser, document_id: str) -> dict | None:
        return self.documents.get_for_user(current_user.id, document_id)

    def get_rsvp(self, current_user: CurrentUser, document_id: str) -> dict | None:
        row = self.documents.get_for_user(current_user.id, document_id)
        if row is None:
            return None
        return self.documents.decode_rsvp(row)
