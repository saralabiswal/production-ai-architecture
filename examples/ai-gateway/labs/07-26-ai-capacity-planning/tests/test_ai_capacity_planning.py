# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import CapacityRequest, WorkloadForecast
from app.service import CapacityPlanningService


def request(
    *,
    key: str,
    route: str = "standard-chat",
    rpm: int = 100,
    input_tokens: int = 200,
    output_tokens: int = 200,
    peak: float = 2.0,
    latency: int = 1000,
    headroom: int = 20,
):
    return CapacityRequest(
        request_id=f"req_{key}",
        tenant_id="tenant_demo",
        forecast=WorkloadForecast(route, rpm, input_tokens, output_tokens, peak, latency),
        headroom_percent=headroom,
        idempotency_key=key,
    )


class AiCapacityPlanningTests(unittest.TestCase):
    def test_ready_when_provider_and_gateway_capacity_are_enough(self):
        service = CapacityPlanningService()

        result = service.plan(request(key="k1"))

        self.assertEqual(result.status, "ready")
        self.assertEqual(result.plan.recommended_action, "capacity_ready")

    def test_gateway_scale_required_when_replicas_are_insufficient(self):
        service = CapacityPlanningService()

        result = service.plan(request(key="k1", rpm=200, input_tokens=300, output_tokens=300))

        self.assertEqual(result.status, "scale_required")
        self.assertEqual(result.reason_codes, ["gateway_replicas_insufficient"])
        self.assertGreater(result.plan.required_replicas, result.plan.current_replicas)

    def test_provider_quota_gap_is_reported_before_gateway_scaling(self):
        service = CapacityPlanningService()

        result = service.plan(request(key="k1", route="limited-chat", rpm=300, input_tokens=400, output_tokens=400))

        self.assertEqual(result.status, "capacity_gap")
        self.assertEqual(result.plan.recommended_action, "request_provider_quota")

    def test_concurrency_can_drive_required_replicas(self):
        service = CapacityPlanningService()

        result = service.plan(request(key="k1", rpm=1200, input_tokens=10, output_tokens=10, latency=2000, headroom=0))

        self.assertEqual(result.status, "scale_required")
        self.assertGreater(result.plan.required_replicas, result.plan.current_replicas)

    def test_headroom_increases_required_tokens(self):
        service = CapacityPlanningService()

        no_headroom = service.plan(request(key="k1", headroom=0))
        with_headroom = service.plan(request(key="k2", headroom=50))

        self.assertGreater(with_headroom.plan.required_tokens_per_minute, no_headroom.plan.required_tokens_per_minute)

    def test_unknown_route_is_denied(self):
        service = CapacityPlanningService()

        result = service.plan(request(key="k1", route="missing"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["unknown_route"])

    def test_idempotency_replays_without_duplicate_audit(self):
        service = CapacityPlanningService()

        first = service.plan(request(key="same"))
        second = service.plan(request(key="same"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.plan, first.plan)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
