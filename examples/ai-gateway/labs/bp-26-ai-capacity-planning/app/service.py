"""Main orchestration for AI capacity planning."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .calculator import build_plan
from .pools import CapacityPoolRepository
from .schemas import CapacityPlan, CapacityRequest, CapacityResponse


class CapacityPlanningService:
    """Build capacity plans from workload forecast and current pool state."""

    def __init__(self, pools: CapacityPoolRepository | None = None, audit: AuditLog | None = None) -> None:
        self.pools = pools or CapacityPoolRepository()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, CapacityResponse] = {}

    def plan(self, request: CapacityRequest) -> CapacityResponse:
        """Sequence 01-07: calculate plan, classify capacity gap, audit, replay."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        pool = self.pools.get(request.forecast.route_id)
        if not pool:
            return self._finish(request, "policy_denied", None, ["unknown_route"])
        if request.headroom_percent < 0:
            return self._finish(request, "policy_denied", None, ["invalid_headroom"])

        plan = build_plan(request.forecast, pool, request.headroom_percent)
        if not plan.provider_quota_ok:
            return self._finish(request, "capacity_gap", plan, ["provider_quota_insufficient"])
        if not plan.gateway_capacity_ok:
            return self._finish(request, "scale_required", plan, ["gateway_replicas_insufficient"])
        return self._finish(request, "ready", plan, ["capacity_ready"])

    def _finish(
        self,
        request: CapacityRequest,
        status: str,
        plan: CapacityPlan | None,
        reason_codes: list[str],
    ) -> CapacityResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, reason_codes)
        response = CapacityResponse(
            request_id=request.request_id,
            status=status,
            plan=plan,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
