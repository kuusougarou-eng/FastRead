from dataclasses import asdict

from worker.app.segmenters.japanese_segmenter import Segment


class RSVPBuilder:
    def build(self, document_id: str, title: str, source_type: str, segments: list[Segment]) -> dict:
        return {
            "document_id": document_id,
            "title": title,
            "source_type": source_type,
            "mode": "shower",
            "estimated_seconds": sum(segment.ms for segment in segments) // 1000,
            "segments": [asdict(segment) for segment in segments],
            "quiz": [],
        }
