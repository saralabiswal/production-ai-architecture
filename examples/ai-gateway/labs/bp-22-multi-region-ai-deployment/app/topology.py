"""Region topology for the multi-region lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .schemas import Region


class RegionTopology:
    """Track serving regions, health, latency, and replication lag."""

    def __init__(self) -> None:
        self.regions: dict[str, Region] = {
            "us-east": Region("us-east", "us", True, 80, 2),
            "us-west": Region("us-west", "us", True, 40, 4),
            "eu-west": Region("eu-west", "eu", True, 110, 3),
        }

    def set_health(self, region_id: str, healthy: bool) -> None:
        """Set region health for tests and outage simulations."""

        self.regions[region_id] = replace(self.regions[region_id], healthy=healthy)

    def set_replication_lag(self, region_id: str, seconds: int) -> None:
        """Set replication lag for freshness-sensitive routing tests."""

        self.regions[region_id] = replace(self.regions[region_id], replication_lag_seconds=seconds)

    def all(self) -> list[Region]:
        """Return all configured regions."""

        return list(self.regions.values())
