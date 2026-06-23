"""Deployment topology and dependency health."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .schemas import DependencyStatus, GatewayInstance


class AvailabilityTopology:
    """Track instances and dependencies for the lab."""

    def __init__(self) -> None:
        self.instances: dict[str, GatewayInstance] = {
            "gw-a1": GatewayInstance("gw-a1", "zone-a"),
            "gw-b1": GatewayInstance("gw-b1", "zone-b"),
            "gw-c1": GatewayInstance("gw-c1", "zone-c"),
        }
        self.dependencies: dict[str, DependencyStatus] = {
            "policy_store": DependencyStatus("policy_store", critical=True, healthy=True),
            "audit_stream": DependencyStatus("audit_stream", critical=False, healthy=True),
            "metrics_sink": DependencyStatus("metrics_sink", critical=False, healthy=True),
        }

    def set_instance_health(self, instance_id: str, healthy: bool) -> None:
        """Set instance health for tests and failure simulations."""

        self.instances[instance_id] = replace(self.instances[instance_id], healthy=healthy)

    def set_instance_fail_markers(self, instance_id: str, markers: set[str]) -> None:
        """Configure an instance to fail when a prompt contains a marker."""

        self.instances[instance_id] = replace(self.instances[instance_id], fail_markers=markers)

    def set_dependency_health(self, name: str, healthy: bool) -> None:
        """Set dependency health for tests and failure simulations."""

        self.dependencies[name] = replace(self.dependencies[name], healthy=healthy)

    def unhealthy_critical_dependencies(self) -> list[str]:
        """Sequence 02: critical dependencies that force fail-closed behavior."""

        return [dep.name for dep in self.dependencies.values() if dep.critical and not dep.healthy]

    def unhealthy_noncritical_dependencies(self) -> list[str]:
        """Sequence 03: noncritical dependencies that cause degraded serving."""

        return [dep.name for dep in self.dependencies.values() if not dep.critical and not dep.healthy]

    def healthy_instances(self, excluded: set[str] | None = None) -> list[GatewayInstance]:
        """Return healthy instances not already tried."""

        excluded = excluded or set()
        return [instance for instance in self.instances.values() if instance.healthy and instance.instance_id not in excluded]
