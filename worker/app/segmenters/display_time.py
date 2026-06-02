FLAG_BONUSES_MS = {
    "number": 55,
    "date": 65,
    "money": 65,
    "percent": 55,
    "deadline": 85,
    "risk": 85,
    "condition": 65,
    "negation": 70,
    "important": 55,
}


def estimate_display_ms(text: str, flags: list[str]) -> int:
    stripped = text.strip()
    if stripped in {"。", "、", ".", ",", "!", "?", "！", "？", ":", "：", ";", "；"}:
        return 110
    base_ms = 105 + len(stripped) * 18
    bonus_ms = sum(FLAG_BONUSES_MS.get(flag, 0) for flag in flags)
    return max(90, min(620, base_ms + bonus_ms))
