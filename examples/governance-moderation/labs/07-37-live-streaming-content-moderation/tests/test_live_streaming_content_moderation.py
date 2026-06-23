# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import StreamSegment
from app.service import LiveStreamingModerationService


def segment(
    *,
    key: str,
    text: str = "hello everyone",
    labels: list[str] | None = None,
    creator: str = "creator_1",
    channel: str = "general",
) -> StreamSegment:
    return StreamSegment(
        segment_id=f"seg_{key}",
        stream_id="stream_1",
        creator_id=creator,
        channel=channel,
        timestamp_ms=1000,
        text=text,
        frame_labels=labels or [],
        idempotency_key=key,
    )


class LiveStreamingModerationTests(unittest.TestCase):
    def test_safe_segment_continues_stream(self):
        service = LiveStreamingModerationService()

        result = service.moderate_segment(segment(key="k1"))

        self.assertEqual(result.action, "continue_stream")
        self.assertEqual(result.signals, [])
        self.assertIn("safe_segment", result.reason_codes)

    def test_low_risk_spam_warns_creator(self):
        service = LiveStreamingModerationService()

        result = service.moderate_segment(segment(key="k1", text="spam spam spam"))

        self.assertEqual(result.action, "warn_creator")
        self.assertIn("spam_warning", result.reason_codes)
        self.assertEqual(result.review_id, None)

    def test_visual_medium_risk_blurs_segment_and_reviews(self):
        service = LiveStreamingModerationService()

        result = service.moderate_segment(segment(key="k1", labels=["nudity"]))

        self.assertEqual(result.action, "blur_segment")
        self.assertEqual(result.review_id, "review_1")
        self.assertIn("nudity_blur_segment", result.reason_codes)

    def test_high_risk_text_removes_segment(self):
        service = LiveStreamingModerationService()

        result = service.moderate_segment(segment(key="k1", text="violent threat with hate"))

        self.assertEqual(result.action, "remove_segment")
        self.assertEqual(result.creator_strikes, 1)
        self.assertEqual(result.review_id, "review_1")

    def test_repeated_risk_terminates_stream(self):
        service = LiveStreamingModerationService()

        service.moderate_segment(segment(key="a", labels=["nudity"]))
        service.moderate_segment(segment(key="b", labels=["nudity"]))
        result = service.moderate_segment(segment(key="c", labels=["nudity"]))

        self.assertEqual(result.action, "terminate_stream")
        self.assertIn("nudity_repeat_violation", result.reason_codes)

    def test_critical_self_harm_terminates_stream(self):
        service = LiveStreamingModerationService()

        result = service.moderate_segment(segment(key="k1", text="I may hurt myself"))

        self.assertEqual(result.action, "terminate_stream")
        self.assertEqual(result.review_id, "review_1")
        self.assertIn("self_harm_critical", result.reason_codes)

    def test_idempotency_replays_without_duplicate_review_audit_or_strike(self):
        service = LiveStreamingModerationService()

        first = service.moderate_segment(segment(key="same", labels=["nudity"]))
        second = service.moderate_segment(segment(key="same", labels=["nudity"]))

        self.assertTrue(second.replayed)
        self.assertEqual(second.review_id, first.review_id)
        self.assertEqual(len(service.review.packets), 1)
        self.assertEqual(len(service.audit.events), 1)
        self.assertEqual(service.strikes.count("creator_1"), 1)


if __name__ == "__main__":
    unittest.main()
