# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import RegionRequest
from app.service import MultiRegionDeploymentService


def request(
    *,
    key: str,
    user_region: str = "us-ca",
    data_classification: str = "general",
    allow_cross_region: bool = True,
):
    return RegionRequest(
        request_id=f"req_{key}",
        tenant_id="tenant_demo",
        user_region=user_region,
        data_classification=data_classification,
        prompt="Summarize regional incident",
        allow_cross_region_failover=allow_cross_region,
        idempotency_key=key,
    )


class MultiRegionAiDeploymentTests(unittest.TestCase):
    def test_lowest_latency_local_region_is_selected(self):
        service = MultiRegionDeploymentService()

        result = service.handle(request(key="k1"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.selected_region_id, "us-west")

    def test_eu_restricted_data_stays_in_eu(self):
        service = MultiRegionDeploymentService()

        result = service.handle(request(key="k1", user_region="eu-de", data_classification="restricted"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.selected_region_id, "eu-west")

    def test_cross_region_failover_when_local_regions_down_and_allowed(self):
        service = MultiRegionDeploymentService()
        service.topology.set_health("us-west", False)
        service.topology.set_health("us-east", False)

        result = service.handle(request(key="k1", data_classification="general", allow_cross_region=True))

        self.assertEqual(result.status, "failed_over")
        self.assertEqual(result.selected_region_id, "eu-west")
        self.assertEqual(result.reason_codes, ["cross_region_failover"])

    def test_cross_region_not_allowed_returns_unavailable_when_local_down(self):
        service = MultiRegionDeploymentService()
        service.topology.set_health("us-west", False)
        service.topology.set_health("us-east", False)

        result = service.handle(request(key="k1", allow_cross_region=False))

        self.assertEqual(result.status, "region_unavailable")
        self.assertEqual(result.reason_codes, ["no_healthy_region"])

    def test_restricted_data_does_not_fail_over_cross_region(self):
        service = MultiRegionDeploymentService()
        service.topology.set_health("us-west", False)
        service.topology.set_health("us-east", False)

        result = service.handle(request(key="k1", data_classification="restricted", allow_cross_region=True))

        self.assertEqual(result.status, "region_unavailable")
        self.assertEqual(result.selected_region_id, None)

    def test_replication_lag_blocks_region(self):
        service = MultiRegionDeploymentService()
        service.topology.set_replication_lag("us-west", 60)
        service.topology.set_replication_lag("us-east", 60)

        result = service.handle(request(key="k1", allow_cross_region=False))

        self.assertEqual(result.status, "region_unavailable")
        self.assertEqual(result.reason_codes, ["replication_lag_too_high"])

    def test_idempotency_replays_without_duplicate_provider_or_audit(self):
        service = MultiRegionDeploymentService()

        first = service.handle(request(key="same"))
        second = service.handle(request(key="same"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.selected_region_id, first.selected_region_id)
        self.assertEqual(service.provider.call_count_by_region["us-west"], 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
