import re

from .base import BaseCracker, CrackedDocument, CrackedPage


class TextCracker(BaseCracker):
    async def crack(self, input_ref: str) -> CrackedDocument:
        text = re.sub(r"[ \t]+", " ", input_ref).strip()
        return CrackedDocument(
            source_type="text",
            title=None,
            pages=[CrackedPage(page=None, text=text)],
            char_count=len(text),
            requires_ocr=False,
        )
