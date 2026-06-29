# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import AudioChunk, StreamStartRequest
from app.service import RealTimeTranscriptionService


def start(stream_id: str, key: str) -> StreamStartRequest:
    return StreamStartRequest(
        request_id=f"req_{key}",
        tenant_id="tenant_demo",
        stream_id=stream_id,
        user_id="user_1",
        locale="en-US",
        idempotency_key=key,
    )


def chunk(stream_id: str, sequence: int, text: str, key: str, *, final: bool = False, latency: int = 100) -> AudioChunk:
    return AudioChunk(
        chunk_id=f"chunk_{key}",
        stream_id=stream_id,
        sequence=sequence,
        text=text,
        is_final=final,
        processing_latency_ms=latency,
        idempotency_key=key,
    )


class RealTimeTranscriptionTests(unittest.TestCase):
    def test_stream_start_is_accepted(self):
        service = RealTimeTranscriptionService()

        result = service.start_stream(start("s1", "start1"))

        self.assertEqual(result.status, "accepted")
        self.assertIn("stream_admitted", result.reason_codes)

    def test_concurrency_limit_rejects_extra_stream(self):
        service = RealTimeTranscriptionService()

        service.start_stream(start("s1", "a"))
        service.start_stream(start("s2", "b"))
        result = service.start_stream(start("s3", "c"))

        self.assertEqual(result.status, "rejected")
        self.assertIn("concurrency_limit_exceeded", result.reason_codes)

    def test_partial_transcript_accumulates_chunks(self):
        service = RealTimeTranscriptionService()
        service.start_stream(start("s1", "start1"))

        service.ingest_chunk(chunk("s1", 1, "hello", "c1"))
        result = service.ingest_chunk(chunk("s1", 2, "world", "c2"))

        self.assertEqual(result.event_type, "partial")
        self.assertEqual(result.transcript, "hello world ...")

    def test_final_transcript_releases_capacity(self):
        service = RealTimeTranscriptionService()
        service.start_stream(start("s1", "a"))
        service.start_stream(start("s2", "b"))

        final = service.ingest_chunk(chunk("s1", 1, "done", "c1", final=True))
        third = service.start_stream(start("s3", "c"))

        self.assertEqual(final.status, "completed")
        self.assertEqual(final.transcript, "done")
        self.assertEqual(third.status, "accepted")

    def test_latency_budget_marks_stream_degraded(self):
        service = RealTimeTranscriptionService()
        service.start_stream(start("s1", "start1"))

        result = service.ingest_chunk(chunk("s1", 1, "slow chunk", "c1", latency=800))

        self.assertEqual(result.status, "degraded")
        self.assertIn("latency_budget_exceeded", result.reason_codes)

    def test_unknown_stream_chunk_is_rejected(self):
        service = RealTimeTranscriptionService()

        result = service.ingest_chunk(chunk("missing", 1, "hello", "c1"))

        self.assertEqual(result.status, "rejected")
        self.assertIn("unknown_or_closed_stream", result.reason_codes)

    def test_idempotency_replays_without_duplicate_audit(self):
        service = RealTimeTranscriptionService()
        service.start_stream(start("s1", "start1"))

        first = service.ingest_chunk(chunk("s1", 1, "hello", "same"))
        second = service.ingest_chunk(chunk("s1", 1, "hello", "same"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.transcript, first.transcript)
        self.assertEqual(len(service.audit.events), 2)


if __name__ == "__main__":
    unittest.main()
