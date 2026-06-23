"""Main orchestration for multi-region AI deployment."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .provider import RegionalProvider
from .router import MultiRegionRouter
from .schemas import RegionRequest, RegionResponse
from .topology import RegionTopology


class MultiRegionDeploymentService:
    """Route a request to the best eligible region and audit the result."""

    def __init__(
        self,
        topology: RegionTopology | None = None,
        provider: RegionalProvider | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.topology = topology or RegionTopology()
        self.router = MultiRegionRouter(self.topology)
        self.provider = provider or RegionalProvider()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, RegionResponse] = {}

    def handle(self, request: RegionRequest) -> RegionResponse:
        """Sequence 01-08: route by residency, health, latency, lag, and replay."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        decision = self.router.choose(request)
        if not decision.selected_region_id:
            return self._finish(request, decision.status, None, "", decision.reason_codes)

        text = self.provider.generate(request, decision.selected_region_id)
        return self._finish(request, decision.status, decision.selected_region_id, text, decision.reason_codes)

    def _finish(
        self,
        request: RegionRequest,
        status: str,
        selected_region_id: str | None,
        text: str,
        reason_codes: list[str],
    ) -> RegionResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, selected_region_id, reason_codes)
        response = RegionResponse(
            request_id=request.request_id,
            status=status,
            selected_region_id=selected_region_id,
            text=text,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
