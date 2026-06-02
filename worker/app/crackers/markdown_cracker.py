import re

from .base import BaseCracker, CrackedDocument, CrackedPage


class MarkdownCracker(BaseCracker):
    async def crack(self, input_ref: str) -> CrackedDocument:
        text = re.sub(r"```.*?```", "", input_ref, flags=re.DOTALL)
        text = re.sub(r"[#>*_`\-]+", " ", text)
        text = re.sub(r"[ \t]+", " ", text).strip()
        return CrackedDocument(
            source_type="markdown",
            title=self._extract_title(input_ref),
            pages=[CrackedPage(page=None, text=text)],
            char_count=len(text),
            requires_ocr=False,
        )

    def _extract_title(self, markdown: str) -> str | None:
        match = re.search(r"^#\s+(.+)$", markdown, flags=re.MULTILINE)
        return match.group(1).strip() if match else None
