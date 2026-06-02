import pytest

from worker.app.crackers.url_cracker import UrlCracker


@pytest.mark.asyncio
async def test_url_cracker_extracts_article_text_and_title(monkeypatch) -> None:
    html = """
    <html>
      <head>
        <title>Noise title</title>
        <meta property="og:title" content="本文タイトル">
      </head>
      <body>
        <nav>メニュー</nav>
        <article>
          <h1>本文タイトル</h1>
          <p>売上高は前年比12%増加しました。</p>
          <p>一方で営業利益率は低下しました。</p>
        </article>
        <footer>フッター</footer>
      </body>
    </html>
    """

    async def fake_fetch(_url: str) -> str:
        return html

    cracker = UrlCracker()
    monkeypatch.setattr(cracker, "_fetch_html", fake_fetch)

    cracked = await cracker.crack("https://example.com/article")

    assert cracked.source_type == "url"
    assert cracked.title == "本文タイトル"
    assert "売上高は前年比12%増加" in cracked.pages[0].text
    assert "メニュー" not in cracked.pages[0].text
    assert "フッター" not in cracked.pages[0].text


@pytest.mark.asyncio
async def test_url_cracker_rejects_non_http_url() -> None:
    cracker = UrlCracker()

    with pytest.raises(ValueError):
        await cracker.crack("file:///etc/passwd")
