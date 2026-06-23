# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import UsageRequest
from app.service import RateLimitCostService


def request(
    *,
    key: str,
    tenant: str = "tenant_demo",
    model: str = "mock-small",
    prompt: str = "Summarize this support ticket",
    max_output: int = 50,
    priority: str = "normal",
) -> UsageRequest:
    return UsageRequest(
        request_id=f"req_{key}",
        tenant_id=tenant,
        app_id="support",
        user_id="user_1",
        model=model,
        prompt=prompt,
        max_output_tokens=max_output,
        priority=priority,
        idempotency_key=key,
    )


class RateLimitingCostManagementTests(unittest.TestCase):
    def test_allowed_request_reserves_budget(self):
        service = RateLimitCostService()

        result = service.authorize(request(key="k1"))

        self.assertEqual(result.status, "allowed")
        self.assertEqual(result.decision, "allow")
        self.assertEqual(result.receipt_id, "receipt_1")
        self.assertEqual(len(service.ledger.receipts), 1)

    def test_unknown_tenant_is_denied(self):
        service = RateLimitCostService()

        result = service.authorize(request(key="k1", tenant="missing"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["unknown_tenant"])

    def test_unpriced_model_is_denied(self):
        service = RateLimitCostService()

        result = service.authorize(request(key="k1", model="unpriced-model"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["model_not_priced"])

    def test_rate_limit_throttles_current_window(self):
        service = RateLimitCostService()

        service.authorize(request(key="k1"))
        service.authorize(request(key="k2"))
        result = service.authorize(request(key="k3"))

        self.assertEqual(result.status, "rate_limited")
        self.assertEqual(result.decision, "throttle")
        self.assertEqual(result.reason_codes, ["requests_per_minute_exceeded"])

    def test_rate_limit_resets_after_window(self):
        service = RateLimitCostService()
        service.authorize(request(key="k1"))
        service.authorize(request(key="k2"))

        service.limiter.clock.advance(60)
        result = service.authorize(request(key="k3"))

        self.assertEqual(result.status, "allowed")

    def test_budget_denies_expensive_request(self):
        service = RateLimitCostService()

        result = service.authorize(request(key="k1", tenant="tenant_low_budget", model="mock-large", max_output=5000))

        self.assertEqual(result.status, "budget_denied")
        self.assertEqual(result.reason_codes, ["daily_budget_exceeded"])
        self.assertEqual(len(service.ledger.receipts), 0)

    def test_high_priority_increases_estimated_cost(self):
        service = RateLimitCostService()

        normal = service.authorize(request(key="k1", priority="normal", max_output=500))
        high = service.authorize(request(key="k2", priority="high", max_output=500))

        self.assertGreater(high.estimate.estimated_cents, normal.estimate.estimated_cents)

    def test_near_budget_warning_is_returned(self):
        service = RateLimitCostService()

        result = service.authorize(request(key="k1", tenant="tenant_demo", model="mock-large", max_output=1100))

        self.assertEqual(result.status, "allowed")
        self.assertIn("budget_nearly_exhausted", result.reason_codes)

    def test_idempotency_replays_without_duplicate_reservation_or_audit(self):
        service = RateLimitCostService()

        first = service.authorize(request(key="same"))
        second = service.authorize(request(key="same"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.receipt_id, first.receipt_id)
        self.assertEqual(len(service.ledger.receipts), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
