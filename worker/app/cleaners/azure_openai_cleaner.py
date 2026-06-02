import os
import asyncio
from pathlib import Path

from worker.app.crackers.base import CrackedDocument

CLEANER_SYSTEM_PROMPT = """あなたは文書を要約するのではなく、RSVP高速表示に適した連続本文へ再構成する専門家です。
原文にない主張を追加してはいけません。
意味を変えてはいけません。
不明な内容を補完してはいけません。
入力がURL/HTML由来の場合、本文の大意と関係しないナビゲーション、広告、関連記事、別リンク紹介、SNS導線、コメント、フッター、著者プロフィール、Cookie文言、重複見出しを捨ててください。
PDF由来の場合、ヘッダー、フッター、ページ番号、抽出ノイズ、重複見出しを捨ててください。
章立てや箇条書きや表は、見出し語を短い文脈として残しつつ、読み上げ可能な自然な日本語の連続本文へ変換してください。
過度に要約せず、主張、因果、条件、例外、数字、日付、金額、割合、期限、否定、注意事項、リスクを必ず保持してください。
一文を長くしすぎず、短い文を連ねてください。
出力は本文のみとし、説明文、前置き、Markdown装飾、箇条書き記号、リンク一覧を含めないでください。"""


class AzureOpenAICleaner:
    """Document cleaner with deterministic fallback and OpenAI-compatible local proxy support."""

    def __init__(self) -> None:
        _load_env_file(Path(".env"))
        self.provider = os.getenv("LLM_PROVIDER", "").lower()
        self.openai_base_url = os.getenv("LLM_OPENAI_BASE_URL", "").rstrip("/")
        self.openai_api_key = os.getenv("LLM_OPENAI_API_KEY", "")
        self.openai_model = os.getenv("LLM_OPENAI_MODEL", "")
        self.openai_path = os.getenv("LLM_OPENAI_CHAT_PATH", "/v1/chat/completions")
        self.strict = os.getenv("LLM_CLEANER_STRICT", "").lower() in {"1", "true", "yes", "on"}
        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "")
        self.deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT_CLEANER") or os.getenv("AZURE_OPENAI_DEPLOYMENT_DEFAULT", "")

    async def clean(self, cracked: CrackedDocument) -> str:
        joined = "\n\n".join(page.text for page in cracked.pages if page.text).strip()
        if self.provider == "openai" and self.openai_base_url and self.openai_api_key and self.openai_model:
            try:
                return await self._clean_with_openai_compatible(joined)
            except Exception:
                if self.strict:
                    raise
                return joined
        return joined

    async def _clean_with_openai_compatible(self, text: str) -> str:
        import httpx

        chunks = self._chunk_text(text)
        cleaned_chunks = []
        for chunk in chunks:
            cleaned_chunks.append(await self._post_chat_completion(chunk))
            await asyncio.sleep(0)
        return "\n\n".join(part.strip() for part in cleaned_chunks if part.strip())

    async def _post_chat_completion(self, text: str) -> str:
        import httpx

        url = f"{self.openai_base_url}{self.openai_path}"
        payload = {
            "model": self.openai_model,
            "messages": [
                {"role": "system", "content": CLEANER_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        "以下の文書をRSVP高速表示向けに整文してください。"
                        "本文に関係しないHTML/ページ由来のノイズは捨て、"
                        "文書の意味が連続して追える短い日本語本文にしてください。\n\n"
                        f"---\n{text}\n---"
                    ),
                },
            ],
            "temperature": 0,
        }
        headers = {
            "Authorization": f"Bearer {self.openai_api_key}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
        return data["choices"][0]["message"]["content"]

    @staticmethod
    def _chunk_text(text: str, max_chars: int = 12000) -> list[str]:
        if len(text) <= max_chars:
            return [text]
        chunks = []
        current = []
        current_len = 0
        for paragraph in text.split("\n\n"):
            paragraph_len = len(paragraph)
            if current and current_len + paragraph_len + 2 > max_chars:
                chunks.append("\n\n".join(current))
                current = []
                current_len = 0
            current.append(paragraph)
            current_len += paragraph_len + 2
        if current:
            chunks.append("\n\n".join(current))
        return chunks


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
