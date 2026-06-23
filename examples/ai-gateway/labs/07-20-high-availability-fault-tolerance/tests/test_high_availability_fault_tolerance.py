# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import AvailabilityRequest
from app.service import HighAvailabilityService


def request(*, key: str, prompt: str = "Summarize outage"):
    return AvailabilityRequest(
        request_id=f"req_{key}",
        tenant_id="tenant_demo",
        prompt=prompt,
        idempotency_key=key,
    )


class HighAvailabilityFaultToleranceTests(unittest.TestCase):
    def test_healthy_instance_serves_request(self):
        service = HighAvailabilityService()

        result = service.handle(request(key="k1"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.served_instance_id, "gw-a1")
        self.assertEqual(result.attempts[0].status, "succeeded")

    def test_unhealthy_primary_zone_routes_to_next_zone(self):
        service = HighAvailabilityService()
        service.topology.set_instance_health("gw-a1", False)

        result = service.handle(request(key="k1"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.served_instance_id, "gw-b1")

    def test_instance_failure_retries_another_instance(self):
        service = HighAvailabilityService()
        service.topology.set_instance_fail_markers("gw-a1", {"fail-a"})

        result = service.handle(request(key="k1", prompt="fail-a"))

        self.assertEqual(result.status, "completed")
        self.assertEqual([attempt.status for attempt in result.attempts], ["failed", "succeeded"])
        self.assertEqual(result.served_instance_id, "gw-b1")

    def test_all_instances_down_returns_unavailable(self):
        service = HighAvailabilityService()
        for instance_id in ["gw-a1", "gw-b1", "gw-c1"]:
            service.topology.set_instance_health(instance_id, False)

        result = service.handle(request(key="k1"))

        self.assertEqual(result.status, "unavailable")
        self.assertEqual(result.reason_codes, ["no_healthy_instances"])

    def test_critical_dependency_down_fails_closed(self):
        service = HighAvailabilityService()
        service.topology.set_dependency_health("policy_store", False)

        result = service.handle(request(key="k1"))

        self.assertEqual(result.status, "unavailable")
        self.assertEqual(result.reason_codes, ["critical_down:policy_store"])
        self.assertEqual(result.attempts, [])

    def test_noncritical_dependency_down_serves_degraded(self):
        service = HighAvailabilityService()
        service.topology.set_dependency_health("metrics_sink", False)

        result = service.handle(request(key="k1"))

        self.assertEqual(result.status, "degraded")
        self.assertEqual(result.served_instance_id, "gw-a1")
        self.assertEqual(result.reason_codes, ["degraded_dependency:metrics_sink"])

    def test_multiple_noncritical_dependencies_are_reported(self):
        service = HighAvailabilityService()
        service.topology.set_dependency_health("metrics_sink", False)
        service.topology.set_dependency_health("audit_stream", False)

        result = service.handle(request(key="k1"))

        self.assertEqual(result.status, "degraded")
        self.assertCountEqual(result.reason_codes, ["degraded_dependency:metrics_sink", "degraded_dependency:audit_stream"])

    def test_idempotency_replays_without_duplicate_audit(self):
        service = HighAvailabilityService()

        first = service.handle(request(key="same"))
        second = service.handle(request(key="same"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.served_instance_id, first.served_instance_id)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
