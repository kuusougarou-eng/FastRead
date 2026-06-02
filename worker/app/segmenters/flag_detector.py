import re

_FLAG_PATTERNS: dict[str, list[str]] = {
    "number": [r"\d+", r"[０-９]+"],
    "percent": [r"%", r"％", r"パーセント"],
    "money": [r"円", r"万円", r"億円", r"\$", r"USD"],
    "date": [r"\d{4}年", r"\d{1,2}月", r"\d{4}-\d{2}-\d{2}"],
    "deadline": [r"期限", r"締切", r"まで", r"必須"],
    "risk": [r"注意", r"禁止", r"違反", r"リスク", r"損失", r"減少", r"低下"],
    "condition": [r"場合", r"ただし", r"条件", r"unless", r"\bif\b"],
    "negation": [r"ない", r"不可", r"禁止", r"できません"],
    "contrast": [r"一方", r"しかし", r"ただし", r"なお"],
    "important": [r"重要", r"必須", r"注意", r"期限", r"リスク"],
}


def detect_flags(text: str) -> list[str]:
    """Detect RSVP flags with deterministic regex/dictionary rules."""
    flags: list[str] = []
    for flag, patterns in _FLAG_PATTERNS.items():
        if any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns):
            flags.append(flag)
    return flags
