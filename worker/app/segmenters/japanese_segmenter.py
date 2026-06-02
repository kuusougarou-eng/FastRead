from dataclasses import dataclass
import re

from .display_time import estimate_display_ms
from .flag_detector import detect_flags


PUNCTUATION = set("。、，,.！？!?；;：:）)]」』")
OPEN_PUNCTUATION = set("（([「『")
PARTICLES = {
    "は",
    "が",
    "を",
    "に",
    "へ",
    "で",
    "と",
    "も",
    "の",
    "や",
    "か",
    "まで",
    "から",
    "より",
    "として",
    "について",
    "では",
    "には",
}
PREFIX_SUFFIXES = {"な", "的", "性"}


@dataclass
class Segment:
    index: int
    text: str
    ms: int
    importance: int
    flags: list[str]
    source_page: int | None = None
    source_start_offset: int | None = None
    source_end_offset: int | None = None


class JapaneseSegmenter:
    """RSVP segmenter optimized for short Japanese word-like flashes.

    The reader should see one lexical unit, or a small particle-attached unit, at
    a time. Numbers, dates, percentages, and money expressions stay intact.
    """

    def segment(self, text: str) -> list[Segment]:
        normalized = self._normalize(text)
        units = self._split_to_rsvp_units(normalized)
        segments: list[Segment] = []
        offset = 0
        for index, unit in enumerate(units):
            flags = detect_flags(unit)
            importance = self._importance(flags)
            start = normalized.find(unit, offset)
            if start < 0:
                start = None
                end = None
            else:
                end = start + len(unit)
                offset = end
            segments.append(
                Segment(
                    index=index,
                    text=unit,
                    ms=estimate_display_ms(unit, flags),
                    importance=importance,
                    flags=flags,
                    source_start_offset=start,
                    source_end_offset=end,
                )
            )
        return segments

    def _normalize(self, text: str) -> str:
        text = re.sub(r"\[\s*\d+\s*\]", " ", text)
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{2,}", "。", text)
        text = re.sub(r"[#>*_`~\-•・]+", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def _split_to_rsvp_units(self, text: str) -> list[str]:
        tokens = self._tokenize(text)
        tokens = self._attach_particles(tokens)
        units: list[str] = []
        for token in tokens:
            units.extend(self._split_oversized_token(token))
        return self._attach_punctuation(units)

    def _tokenize(self, text: str) -> list[str]:
        pattern = re.compile(
            r"""
            \d{4}[-/年]\d{1,2}(?:[-/月]\d{1,2}日?)?
            |\d[\d,]*(?:\.\d+)?\s?(?:%|％|パーセント|円|万円|億円|兆円|USD|ドル|ポイント|pt|件|人|社|ページ|文字|秒|分|時間|日|月|年|カ国|ヶ国|か国|拠点|位)?
            |[A-Za-z]+(?:[-_][A-Za-z0-9]+)*
            |[ァ-ヶー]+
            |[一-龥々〆ヵヶ]+[ぁ-んー]*
            |[ぁ-ん]+
            |[。、，,.！？!?；;：:（）()\[\]「」『』]
            |\S
            """,
            re.VERBOSE,
        )
        return [match.group(0).strip() for match in pattern.finditer(text) if match.group(0).strip()]

    def _attach_particles(self, tokens: list[str]) -> list[str]:
        tokens = self._join_number_context(tokens)
        result: list[str] = []
        i = 0
        while i < len(tokens):
            token = tokens[i]
            if token in OPEN_PUNCTUATION:
                i += 1
                continue
            if token in PUNCTUATION:
                result.append(token)
                i += 1
                continue
            if i + 1 < len(tokens) and tokens[i + 1] in PREFIX_SUFFIXES and len(token + tokens[i + 1]) <= 10:
                result.append(token + tokens[i + 1])
                i += 2
                continue
            if i + 1 < len(tokens) and tokens[i + 1] in PARTICLES and len(token + tokens[i + 1]) <= 10:
                result.append(token + tokens[i + 1])
                i += 2
                continue
            if token in PARTICLES and result and result[-1] not in PUNCTUATION and len(result[-1] + token) <= 10:
                result[-1] += token
            else:
                result.append(token)
            i += 1
        return result

    def _join_number_context(self, tokens: list[str]) -> list[str]:
        result: list[str] = []
        i = 0
        while i < len(tokens):
            token = tokens[i]
            if token == "第" and i + 1 < len(tokens) and self._is_number_token(tokens[i + 1]):
                result.append("第" + tokens[i + 1])
                i += 2
                continue
            if token.endswith("第") and len(token) > 1 and i + 1 < len(tokens) and self._is_number_token(tokens[i + 1]):
                result.append(token[:-1])
                token = "第" + tokens[i + 1]
                i += 1
            if self._is_number_token(token) and i + 1 < len(tokens):
                following = tokens[i + 1]
                if following == "大" and i + 2 < len(tokens) and tokens[i + 2] == "ファーム":
                    result.append(token + "大ファーム")
                    i += 3
                    continue
                if following in {"大会計事務所", "大ファーム", "位", "位を", "位に"} and len(token + following) <= 12:
                    result.append(token + following)
                    i += 2
                    continue
            result.append(token)
            i += 1
        return result

    @staticmethod
    def _is_number_token(token: str) -> bool:
        return bool(re.fullmatch(r"第?\d[\d,]*(?:\.\d+)?(?:%|％|パーセント|円|万円|億円|兆円|USD|ドル|ポイント|pt|件|人|社|ページ|文字|秒|分|時間|日|月|年|カ国|ヶ国|か国|拠点|位)?", token))

    def _split_oversized_token(self, token: str) -> list[str]:
        if len(token) <= 18 or detect_flags(token):
            return [token]
        if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]+", token):
            return [token] if len(token) <= 24 else [token[i : i + 12] for i in range(0, len(token), 12)]
        chunks = [token[i : i + 12] for i in range(0, len(token), 12)]
        return chunks or [token]

    def _attach_punctuation(self, units: list[str]) -> list[str]:
        result: list[str] = []
        for unit in units:
            if unit in PUNCTUATION and result:
                result[-1] += unit
            elif unit and unit not in OPEN_PUNCTUATION:
                result.append(unit)
        return result

    def _importance(self, flags: list[str]) -> int:
        if any(flag in flags for flag in ["deadline", "risk", "negation", "important"]):
            return 3
        if any(flag in flags for flag in ["number", "date", "money", "percent", "condition", "contrast"]):
            return 2
        return 0
