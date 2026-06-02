import re
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

from .base import BaseCracker, CrackedDocument, CrackedPage


class UrlCracker(BaseCracker):
    async def crack(self, input_ref: str) -> CrackedDocument:
        url = self._validate_url(input_ref)
        html = await self._fetch_html(url)
        title, text = self._extract_readable_text(html, url)
        return CrackedDocument(
            source_type="url",
            title=title,
            pages=[CrackedPage(page=None, text=text)],
            char_count=len(text),
            requires_ocr=False,
        )

    async def _fetch_html(self, url: str) -> str:
        headers = {
            "User-Agent": "ReadingShowerBot/0.1 (+local MVP URL fetch)",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
            try:
                response = await client.get(url, headers=headers)
                response.raise_for_status()
            except httpx.HTTPError as exc:
                raise ValueError("URL fetch failed") from exc
            content_type = response.headers.get("content-type", "")
            if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
                raise ValueError("URL did not return HTML content")
            return response.text

    def _extract_readable_text(self, html: str, url: str) -> tuple[str, str]:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg", "canvas", "iframe", "form", "template"]):
            tag.decompose()
        noise_selectors = [
            "nav",
            "footer",
            "aside",
            "header",
            "[role='navigation']",
            "[role='banner']",
            "[role='contentinfo']",
            "[aria-label*='breadcrumb' i]",
            ".advertisement",
            ".ad",
            ".ads",
            ".breadcrumb",
            ".breadcrumbs",
            ".cookie",
            ".comments",
            ".comment",
            ".related",
            ".recommend",
            ".recommended",
            ".share",
            ".social",
            ".sidebar",
            ".newsletter",
            ".ranking",
            ".popular",
            ".pickup",
        ]
        for selector in noise_selectors:
            for tag in soup.select(selector):
                tag.decompose()

        title = self._extract_title(soup, url)
        container = self._best_container(soup)
        text = self._extract_content_lines(container)
        text = self._normalize_text(text)
        if len(text) < 80:
            body = soup.body or soup
            text = self._normalize_text(self._extract_content_lines(body))
        if not text:
            raise ValueError("No readable text found in URL")
        return title, text

    def _best_container(self, soup: BeautifulSoup):
        candidates = soup.find_all(["article", "main", "section", "div", "body"])
        if not candidates:
            return soup
        return max(candidates, key=self._container_score)

    def _container_score(self, tag) -> float:
        text = tag.get_text(" ")
        normalized = re.sub(r"\s+", "", text)
        link_text = " ".join(anchor.get_text(" ") for anchor in tag.find_all("a"))
        link_density = len(re.sub(r"\s+", "", link_text)) / max(len(normalized), 1)
        sentence_bonus = len(re.findall(r"[。.!?！？]", text)) * 80
        paragraph_bonus = len(tag.find_all(["p", "h1", "h2", "h3", "li"])) * 25
        return len(normalized) + sentence_bonus + paragraph_bonus - (link_density * len(normalized) * 1.8)

    def _extract_content_lines(self, container) -> str:
        lines: list[str] = []
        for tag in container.find_all(["h1", "h2", "h3", "p", "li", "blockquote"], recursive=True):
            if self._is_boilerplate_tag(tag):
                continue
            line = self._normalize_inline(tag.get_text(" "))
            if self._is_boilerplate_line(line):
                continue
            lines.append(line)
        if not lines:
            lines = [line.strip() for line in container.get_text("\n").splitlines()]
        return "\n".join(self._dedupe_lines(lines))

    def _is_boilerplate_tag(self, tag) -> bool:
        text = self._normalize_inline(tag.get_text(" "))
        normalized = re.sub(r"\s+", "", text)
        if not normalized:
            return True
        link_text = "".join(anchor.get_text(" ") for anchor in tag.find_all("a"))
        link_density = len(re.sub(r"\s+", "", link_text)) / max(len(normalized), 1)
        return link_density > 0.55 and len(normalized) < 160

    @staticmethod
    def _is_boilerplate_line(line: str) -> bool:
        if len(line) < 8:
            return True
        patterns = [
            r"関連記事",
            r"おすすめ",
            r"こちらも",
            r"シェア",
            r"フォロー",
            r"ログイン",
            r"会員登録",
            r"購読",
            r"広告",
            r"コメント",
            r"続きを読む",
            r"もっと見る",
            r"cookie",
            r"privacy",
            r"terms",
        ]
        return any(re.search(pattern, line, re.IGNORECASE) for pattern in patterns)

    @staticmethod
    def _normalize_inline(text: str) -> str:
        return re.sub(r"\s+", " ", text).strip()

    @staticmethod
    def _dedupe_lines(lines: list[str]) -> list[str]:
        result: list[str] = []
        seen: set[str] = set()
        for line in lines:
            key = re.sub(r"\s+", "", line)
            if not key or key in seen:
                continue
            seen.add(key)
            result.append(line)
        return result

    @staticmethod
    def _extract_title(soup: BeautifulSoup, url: str) -> str:
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            return str(og_title["content"]).strip()
        if soup.title and soup.title.string:
            return soup.title.string.strip()
        parsed = urlparse(url)
        return parsed.netloc or "URL Document"

    @staticmethod
    def _normalize_text(text: str) -> str:
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    @staticmethod
    def _validate_url(value: str) -> str:
        parsed = urlparse(value.strip())
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("Valid http(s) URL is required")
        return value.strip()
