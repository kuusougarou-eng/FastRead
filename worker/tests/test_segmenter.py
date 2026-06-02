from worker.app.builders.rsvp_builder import RSVPBuilder
from worker.app.segmenters.display_time import estimate_display_ms
from worker.app.segmenters.flag_detector import detect_flags
from worker.app.segmenters.japanese_segmenter import JapaneseSegmenter


def test_detect_flags_for_numbers_deadline_risk_and_negation() -> None:
    flags = detect_flags("2026年5月30日までに対応必須。対応しない場合はリスクが増加します。")

    assert "number" in flags
    assert "date" in flags
    assert "deadline" in flags
    assert "risk" in flags
    assert "condition" in flags
    assert "negation" in flags
    assert "important" in flags


def test_display_time_applies_bounds_and_flag_bonuses() -> None:
    assert estimate_display_ms("短い", []) == 141
    assert estimate_display_ms("売上高は前年比12%増加", ["number", "important"]) > 105 + len("売上高は前年比12%増加") * 18
    assert estimate_display_ms("とても長い" * 100, ["risk"]) == 620


def test_segmenter_outputs_short_rsvp_units() -> None:
    segments = JapaneseSegmenter().segment("営業利益率は前年比3.2ポイント低下。一方で売上高は12%増加しました。")

    texts = [segment.text for segment in segments]
    assert "営業利益率は" in texts
    assert "3.2ポイント" in texts
    assert "12%" in texts
    assert "重要な" in [segment.text for segment in JapaneseSegmenter().segment("重要な期限です。")]
    assert max(len(text) for text in texts) <= 18
    assert any(segment.importance >= 2 for segment in segments)


def test_segmenter_preserves_wikipedia_like_terms_numbers_and_verb_endings() -> None:
    text = "世界157カ国742拠点に276,000人のスタッフを擁するプロフェッショナル サービス ファームである [ 1 ] 。世界第2位を獲得。第1位。4 大 ファーム。"
    segments = JapaneseSegmenter().segment(text)
    texts = [segment.text for segment in segments]

    assert "157カ国" in texts
    assert "742拠点に" in texts
    assert "276,000人の" in texts
    assert "擁する" in texts
    assert "プロフェッショナル" in texts
    assert "サービス" in texts
    assert "ファーム" in texts
    assert "世界" in texts
    assert "第2位を" in texts
    assert "第1位。" in texts
    assert "4大ファーム。" in texts
    assert not any("[ 1 ]" in segment.text or "1]。" in segment.text for segment in segments)


def test_segmenter_handles_long_english_url_text() -> None:
    segments = JapaneseSegmenter().segment(
        "Example Domain This domain is for use in documentation examples without needing permission. Avoid use in operations."
    )

    assert segments
    assert all(segment.text for segment in segments)
    assert "documentation" in [segment.text for segment in segments]


def test_rsvp_builder_outputs_frontend_ready_json() -> None:
    segments = JapaneseSegmenter().segment("重要な期限は2026-05-30です。")
    result = RSVPBuilder().build("doc-1", "月次報告", "text", segments)

    assert result["document_id"] == "doc-1"
    assert result["mode"] == "shower"
    assert result["estimated_seconds"] >= 1
    assert result["segments"][0]["index"] == 0
    assert result["quiz"] == []
