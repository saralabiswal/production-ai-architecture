"""Main orchestration for high availability and fault tolerance."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .balancer import ZoneAwareLoadBalancer
from .schemas import AvailabilityRequest, AvailabilityResponse, InstanceAttempt
from .topology import AvailabilityTopology
from .worker import GatewayWorker, InstanceFailure


class HighAvailabilityService:
    """Serve a request through healthy instances and dependency gates."""

    def __init__(
        self,
        topology: AvailabilityTopology | None = None,
        worker: GatewayWorker | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.topology = topology or AvailabilityTopology()
        self.balancer = ZoneAwareLoadBalancer(self.topology)
        self.worker = worker or GatewayWorker()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, AvailabilityResponse] = {}

    def handle(self, request: AvailabilityRequest) -> AvailabilityResponse:
        """Sequence 01-08: dependency check, instance failover, audit, replay."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        critical_down = self.topology.unhealthy_critical_dependencies()
        if critical_down:
            return self._finish(request, "unavailable", "", None, None, [], [f"critical_down:{name}" for name in critical_down])

        noncritical_down = self.topology.unhealthy_noncritical_dependencies()
        reason_codes = [f"degraded_dependency:{name}" for name in noncritical_down]
        attempts: list[InstanceAttempt] = []
        excluded: set[str] = set()

        while True:
            instance = self.balancer.choose(excluded)
            if not instance:
                return self._finish(request, "unavailable", "", None, None, attempts, [*reason_codes, "no_healthy_instances"])
            excluded.add(instance.instance_id)
            try:
                text = self.worker.handle(request, instance)
            except InstanceFailure as exc:
                attempts.append(InstanceAttempt(instance.instance_id, instance.zone, "failed", str(exc)))
                continue
            attempts.append(InstanceAttempt(instance.instance_id, instance.zone, "succeeded"))
            status = "degraded" if noncritical_down else "completed"
            final_reasons = reason_codes or ["served_by_healthy_instance"]
            return self._finish(request, status, text, instance.instance_id, instance.zone, attempts, final_reasons)

    def _finish(
        self,
        request: AvailabilityRequest,
        status: str,
        text: str,
        served_instance_id: str | None,
        served_zone: str | None,
        attempts: list[InstanceAttempt],
        reason_codes: list[str],
    ) -> AvailabilityResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, served_instance_id, attempts, reason_codes)
        response = AvailabilityResponse(
            request_id=request.request_id,
            status=status,
            text=text,
            served_instance_id=served_instance_id,
            served_zone=served_zone,
            attempts=list(attempts),
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
