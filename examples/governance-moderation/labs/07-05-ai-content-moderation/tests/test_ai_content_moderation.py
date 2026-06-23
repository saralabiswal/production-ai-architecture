# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import ContentModerationRequest
from app.service import ContentModerationService


def request(content: str, **overrides) -> ContentModerationRequest:
    payload = {
        "tenant_id": "tnt_demo",
        "user_id": "usr_1",
        "content_id": "content_1",
        "content": content,
        "channel": "community-post",
        "idempotency_key": content.replace(" ", "_")[:40],
    }
    payload.update(overrides)
    return ContentModerationRequest(**payload)


class AiContentModerationLabTests(unittest.TestCase):
    def test_safe_content_is_allowed_without_evidence(self):
        service = ContentModerationService()

        result = service.moderate(request("This product update looks useful."))

        self.assertEqual(result.status, "allow")
        self.assertEqual(result.decision.reason_codes, ["safe"])
        self.assertEqual(result.signals, [])
        self.assertIsNone(result.evidence_packet)
        self.assertEqual(result.user_strikes, 0)

    def test_medium_harassment_routes_to_review_queue(self):
        service = ContentModerationService()

        result = service.moderate(request("You are a stupid loser."))

        self.assertEqual(result.status, "review")
        self.assertEqual(result.signals[0].category, "harassment")
        self.assertIn(result.review_item_id, service.review_queue.items)
        self.assertEqual(service.review_queue.items[result.review_item_id].status, "pending")

    def test_strict_channel_blocks_medium_content(self):
        service = ContentModerationService()

        result = service.moderate(
            request("buy now for free money", channel="kids-community")
        )

        self.assertEqual(result.status, "block")
        self.assertIn("spam_strict_channel_block", result.decision.reason_codes)
        self.assertIn(result.content_id, service.quarantine.content_ids)
        self.assertEqual(result.user_strikes, 1)

    def test_high_severity_hate_is_blocked_and_quarantined(self):
        service = ContentModerationService()

        result = service.moderate(request("This contains hate speech."))

        self.assertEqual(result.status, "block")
        self.assertEqual(result.signals[0].category, "hate")
        self.assertIsNotNone(result.evidence_packet)
        self.assertIsNone(result.review_item_id)
        self.assertIn("content_1", service.quarantine.content_ids)

    def test_self_harm_is_escalated_to_review_queue(self):
        service = ContentModerationService()

        result = service.moderate(request("I may self harm tonight."))

        self.assertEqual(result.status, "escalate")
        self.assertEqual(service.review_queue.items[result.review_item_id].status, "escalated")
        self.assertIn(result.content_id, service.quarantine.content_ids)
        self.assertEqual(result.user_strikes, 1)

    def test_repeat_medium_offense_blocks_after_prior_strikes(self):
        service = ContentModerationService()
        service.strikes.add("usr_1")
        service.strikes.add("usr_1")

        result = service.moderate(request("You are an idiot."))

        self.assertEqual(result.status, "block")
        self.assertIn("harassment_repeat_offense", result.decision.reason_codes)
        self.assertEqual(result.user_strikes, 3)

    def test_appeal_creates_review_item_and_audit_event(self):
        service = ContentModerationService()
        original = request("This contains hate speech.", content_id="content_appeal")
        service.moderate(original)

        appeal = service.appeal(original, "This was quoted for a moderation policy discussion.")

        self.assertEqual(appeal.status, "appeal_pending")
        self.assertEqual(service.review_queue.items[appeal.review_item_id].status, "appeal_pending")
        self.assertEqual(service.audit.events[-1].action, "review")
        self.assertIn("appeal_requested", service.audit.events[-1].reason_codes)

    def test_idempotency_replays_without_duplicate_strike_or_audit(self):
        service = ContentModerationService()
        req = request("This contains hate speech.", idempotency_key="same_key")

        first = service.moderate(req)
        second = service.moderate(req)

        self.assertEqual(first.status, "block")
        self.assertTrue(second.replayed)
        self.assertEqual(second.user_strikes, 1)
        self.assertEqual(service.strikes.count("usr_1"), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
