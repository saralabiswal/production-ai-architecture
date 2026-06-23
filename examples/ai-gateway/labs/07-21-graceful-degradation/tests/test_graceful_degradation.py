# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import DegradationRequest
from app.service import GracefulDegradationService


def request(
    *,
    key: str,
    content: str = "Summarize the account update",
    allow_cached: bool = True,
    allow_template: bool = True,
    require_fresh: bool = False,
):
    return DegradationRequest(
        request_id=f"req_{key}",
        tenant_id="tenant_demo",
        task="summarize",
        content=content,
        allow_cached=allow_cached,
        allow_template=allow_template,
        require_fresh=require_fresh,
        idempotency_key=key,
    )


class GracefulDegradationTests(unittest.TestCase):
    def test_model_success_updates_cache(self):
        service = GracefulDegradationService()

        result = service.handle(request(key="k1"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.source, "model")
        self.assertEqual(service.cache.get(request(key="lookup")), result.text)

    def test_model_failure_uses_cached_response(self):
        service = GracefulDegradationService()
        service.handle(request(key="seed"))

        result = service.handle(request(key="k1", content="model-down"))

        self.assertEqual(result.status, "degraded")
        self.assertEqual(result.source, "cache")

    def test_model_failure_uses_template_when_no_cache(self):
        service = GracefulDegradationService()

        result = service.handle(request(key="k1", content="model-down"))

        self.assertEqual(result.status, "degraded")
        self.assertEqual(result.source, "template")
        self.assertIn("cannot generate a full answer", result.text)

    def test_high_risk_request_queues_review(self):
        service = GracefulDegradationService()

        result = service.handle(request(key="k1", content="model-down medical question"))

        self.assertEqual(result.status, "queued_review")
        self.assertEqual(result.source, "human_review")
        self.assertEqual(result.review_ticket_id, "review_1")

    def test_require_fresh_disallows_cache_and_template(self):
        service = GracefulDegradationService()
        service.handle(request(key="seed"))

        result = service.handle(request(key="k1", content="model-down", require_fresh=True))

        self.assertEqual(result.status, "unavailable")
        self.assertEqual(result.reason_codes, ["model_unavailable", "no_allowed_fallback"])

    def test_no_fallback_allowed_returns_unavailable(self):
        service = GracefulDegradationService()

        result = service.handle(request(key="k1", content="model-down", allow_cached=False, allow_template=False))

        self.assertEqual(result.status, "unavailable")
        self.assertEqual(result.source, "none")

    def test_idempotency_replays_without_duplicate_review_or_audit(self):
        service = GracefulDegradationService()

        first = service.handle(request(key="same", content="model-down medical question"))
        second = service.handle(request(key="same", content="model-down medical question"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.review_ticket_id, first.review_ticket_id)
        self.assertEqual(len(service.review.tickets), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
