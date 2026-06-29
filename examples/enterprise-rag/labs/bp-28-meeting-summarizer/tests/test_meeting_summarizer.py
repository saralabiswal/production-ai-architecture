# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import MeetingTranscript, SummarizeRequest
from app.service import MeetingSummarizerService


TRANSCRIPT = (
    "Alice reviewed launch status. Bob confirmed the support plan. "
    "ACTION Bob: send support readiness checklist. Carol discussed risk tracking. "
    "ACTION Alice: publish launch notes."
)


def request(*, key: str, tenant: str = "tenant_demo", groups: set[str] | None = None, priority: str = "normal"):
    meeting = MeetingTranscript(
        meeting_id="meet_1",
        tenant_id="tenant_demo",
        title="Launch Sync",
        transcript=TRANSCRIPT,
        owner_groups={"product"},
    )
    return SummarizeRequest(
        request_id=f"req_{key}",
        tenant_id=tenant,
        meeting=meeting,
        requester_groups=groups if groups is not None else {"product"},
        priority=priority,
        idempotency_key=key,
    )


class MeetingSummarizerTests(unittest.TestCase):
    def test_meeting_is_chunked_and_summarized(self):
        service = MeetingSummarizerService()

        result = service.summarize(request(key="k1"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.chunk_count, 3)
        self.assertIn("Launch Sync", result.summary)
        self.assertIn("Alice reviewed launch status", result.summary)

    def test_action_items_are_extracted(self):
        service = MeetingSummarizerService()

        result = service.summarize(request(key="k1"))

        self.assertEqual(len(result.action_items), 2)
        self.assertEqual(result.action_items[0].owner, "Bob")

    def test_access_policy_denies_wrong_group(self):
        service = MeetingSummarizerService()

        result = service.summarize(request(key="k1", groups={"sales"}))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["meeting_access_denied"])

    def test_tenant_mismatch_is_denied(self):
        service = MeetingSummarizerService()

        result = service.summarize(request(key="k1", tenant="other_tenant"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["tenant_mismatch"])

    def test_bulk_job_is_queued(self):
        service = MeetingSummarizerService()

        result = service.summarize(request(key="k1", priority="bulk"))

        self.assertEqual(result.status, "queued")
        self.assertEqual(service.scheduler.queued_request_ids, ["req_k1"])

    def test_invalid_priority_is_denied(self):
        service = MeetingSummarizerService()

        result = service.summarize(request(key="k1", priority="urgent"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["invalid_priority"])

    def test_idempotency_replays_without_duplicate_queue_or_audit(self):
        service = MeetingSummarizerService()

        first = service.summarize(request(key="same", priority="bulk"))
        second = service.summarize(request(key="same", priority="bulk"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.status, first.status)
        self.assertEqual(service.scheduler.queued_request_ids, ["req_same"])
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
