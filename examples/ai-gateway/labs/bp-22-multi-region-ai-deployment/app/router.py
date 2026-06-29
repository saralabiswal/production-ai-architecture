"""Latency-aware multi-region router."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .residency import eligible_regions, required_residency_group
from .schemas import RegionDecision, RegionRequest
from .topology import RegionTopology

MAX_REPLICATION_LAG_SECONDS = 30


class MultiRegionRouter:
    """Choose a serving region after residency, health, and lag checks."""

    def __init__(self, topology: RegionTopology) -> None:
        self.topology = topology

    def choose(self, request: RegionRequest) -> RegionDecision:
        """Sequence 02-05: filter candidates and select lowest-latency region."""

        residency_candidates = eligible_regions(request, self.topology.all())
        candidate_ids = [region.region_id for region in residency_candidates]
        healthy = [region for region in residency_candidates if region.healthy]
        fresh = [region for region in healthy if region.replication_lag_seconds <= MAX_REPLICATION_LAG_SECONDS]
        if not candidate_ids:
            return RegionDecision("policy_denied", None, [], ["no_residency_region"])
        if not healthy:
            return RegionDecision("region_unavailable", None, candidate_ids, ["no_healthy_region"])
        if not fresh:
            return RegionDecision("region_unavailable", None, candidate_ids, ["replication_lag_too_high"])

        selected = sorted(fresh, key=lambda region: (region.latency_ms, region.region_id))[0]
        required = required_residency_group(request)
        status = "failed_over" if selected.residency_group != required else "completed"
        reason = "cross_region_failover" if status == "failed_over" else "local_region_selected"
        return RegionDecision(status, selected.region_id, [region.region_id for region in fresh], [reason])
