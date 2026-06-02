from dataclasses import dataclass
from typing import Literal


@dataclass
class CrackedPage:
    page: int | None
    text: str


@dataclass
class CrackedDocument:
    source_type: Literal["url", "pdf", "text", "markdown"]
    title: str | None
    pages: list[CrackedPage]
    char_count: int
    requires_ocr: bool = False


class BaseCracker:
    async def crack(self, input_ref: str) -> CrackedDocument:
        raise NotImplementedError
