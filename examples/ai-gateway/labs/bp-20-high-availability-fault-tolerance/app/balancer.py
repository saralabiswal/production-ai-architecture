"""Simple deterministic load balancer."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import GatewayInstance
from .topology import AvailabilityTopology


class ZoneAwareLoadBalancer:
    """Choose a healthy instance, preferring zone spread by configured order."""

    def __init__(self, topology: AvailabilityTopology) -> None:
        self.topology = topology

    def choose(self, excluded: set[str] | None = None) -> GatewayInstance | None:
        """Sequence 04: pick the next available gateway instance."""

        candidates = self.topology.healthy_instances(excluded)
        if not candidates:
            return None
        return sorted(candidates, key=lambda item: (item.zone, item.instance_id))[0]
