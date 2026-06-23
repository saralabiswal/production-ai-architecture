"""Capacity pool repository."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import CapacityPool


class CapacityPoolRepository:
    """Return current provider quota and gateway capacity."""

    def __init__(self) -> None:
        self.pools = {
            "standard-chat": CapacityPool(
                route_id="standard-chat",
                provider_tokens_per_minute=500_000,
                gateway_replicas=3,
                tokens_per_replica_per_minute=40_000,
                max_concurrency_per_replica=20,
            ),
            "limited-chat": CapacityPool(
                route_id="limited-chat",
                provider_tokens_per_minute=20_000,
                gateway_replicas=1,
                tokens_per_replica_per_minute=20_000,
                max_concurrency_per_replica=5,
            ),
        }

    def get(self, route_id: str) -> CapacityPool | None:
        """Sequence 02: load capacity state for the requested route."""

        return self.pools.get(route_id)
