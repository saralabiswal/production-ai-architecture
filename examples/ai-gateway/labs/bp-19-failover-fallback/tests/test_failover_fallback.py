# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import FailoverRequest
from app.service import FailoverFallbackService


def request(*, key: str, prompt: str = "Summarize incident", route: str = "quality-primary", allow_degraded: bool = True):
    return FailoverRequest(
        request_id=f"req_{key}",
        tenant_id="tenant_demo",
        route_id=route,
        prompt=prompt,
        allow_degraded=allow_degraded,
        idempotency_key=key,
    )


class FailoverFallbackTests(unittest.TestCase):
    def test_primary_success_uses_primary_route(self):
        service = FailoverFallbackService()

        result = service.handle(request(key="k1"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.served_route_id, "quality-primary")
        self.assertEqual(result.attempts[0].status, "succeeded")

    def test_primary_failure_uses_fallback_when_degraded_allowed(self):
        service = FailoverFallbackService()

        result = service.handle(request(key="k1", prompt="fail-primary"))

        self.assertEqual(result.status, "degraded")
        self.assertEqual(result.served_route_id, "quality-fallback")
        self.assertEqual([attempt.status for attempt in result.attempts], ["failed", "succeeded"])

    def test_degraded_not_allowed_returns_failure(self):
        service = FailoverFallbackService()

        result = service.handle(request(key="k1", prompt="fail-primary", allow_degraded=False))

        self.assertEqual(result.status, "provider_failed")
        self.assertEqual(result.reason_codes, ["degraded_not_allowed"])
        self.assertEqual(len(result.attempts), 1)

    def test_missing_fallback_returns_failure(self):
        service = FailoverFallbackService()

        result = service.handle(request(key="k1", prompt="fail-primary", route="no-fallback"))

        self.assertEqual(result.status, "provider_failed")
        self.assertEqual(result.reason_codes, ["no_fallback_route"])

    def test_unhealthy_primary_is_skipped_and_fallback_serves(self):
        service = FailoverFallbackService()
        service.health.set_health("provider_a", False)

        result = service.handle(request(key="k1"))

        self.assertEqual(result.status, "degraded")
        self.assertEqual(result.attempts[0].status, "skipped")
        self.assertEqual(result.served_route_id, "quality-fallback")

    def test_fallback_failure_returns_all_routes_failed(self):
        service = FailoverFallbackService()

        result = service.handle(request(key="k1", prompt="fail-primary fail-fallback"))

        self.assertEqual(result.status, "provider_failed")
        self.assertEqual(result.reason_codes, ["all_routes_failed"])
        self.assertEqual([attempt.status for attempt in result.attempts], ["failed", "failed"])

    def test_circuit_opens_after_repeated_primary_failures(self):
        service = FailoverFallbackService()
        service.handle(request(key="k1", prompt="fail-primary"))
        service.handle(request(key="k2", prompt="fail-primary"))

        result = service.handle(request(key="k3"))

        self.assertEqual(result.attempts[0].status, "skipped")
        self.assertEqual(service.health.failure_count("provider_a"), 2)

    def test_unknown_route_is_denied(self):
        service = FailoverFallbackService()

        result = service.handle(request(key="k1", route="missing-route"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["unknown_route"])

    def test_idempotency_replays_without_duplicate_provider_or_audit(self):
        service = FailoverFallbackService()

        first = service.handle(request(key="same", prompt="fail-primary"))
        second = service.handle(request(key="same", prompt="fail-primary"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.served_route_id, first.served_route_id)
        self.assertEqual(service.providers["provider_a"].call_count, 1)
        self.assertEqual(service.providers["provider_b"].call_count, 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
