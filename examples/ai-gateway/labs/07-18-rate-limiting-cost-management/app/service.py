"""Main orchestration for rate limiting and cost management."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .budget import BudgetLedger
from .cost import estimate_cost
from .plans import TenantPlanRepository
from .rate_limit import FixedWindowRateLimiter
from .schemas import CostEstimate, GatewayUsageResponse, UsageReceipt, UsageRequest


class RateLimitCostService:
    """Decide whether an AI API request may proceed to the provider."""

    def __init__(
        self,
        plans: TenantPlanRepository | None = None,
        limiter: FixedWindowRateLimiter | None = None,
        ledger: BudgetLedger | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.plans = plans or TenantPlanRepository()
        self.limiter = limiter or FixedWindowRateLimiter()
        self.ledger = ledger or BudgetLedger()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, GatewayUsageResponse] = {}

    def authorize(self, request: UsageRequest) -> GatewayUsageResponse:
        """Sequence 01-07: rate-limit, estimate cost, reserve budget, audit."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        plan = self.plans.get(request.tenant_id)
        if not plan:
            return self._finish(request, "policy_denied", "deny", None, None, ["unknown_tenant"])

        if request.model not in plan.model_price_per_1k_tokens_cents:
            return self._finish(request, "policy_denied", "deny", None, None, ["model_not_priced"])

        if not self.limiter.allow(request.tenant_id, plan.requests_per_minute):
            return self._finish(request, "rate_limited", "throttle", None, None, ["requests_per_minute_exceeded"])

        estimate = estimate_cost(request, plan)
        receipt = self.ledger.reserve(request.tenant_id, request.request_id, plan.daily_budget_cents, estimate.estimated_cents)
        if not receipt:
            return self._finish(request, "budget_denied", "deny", estimate, None, ["daily_budget_exceeded"])

        warnings = []
        remaining = receipt.remaining_budget_cents
        if remaining <= max(1, plan.daily_budget_cents // 10):
            warnings.append("budget_nearly_exhausted")
        return self._finish(request, "allowed", "allow", estimate, receipt, warnings)

    def _finish(
        self,
        request: UsageRequest,
        status: str,
        decision: str,
        estimate: CostEstimate | None,
        receipt: UsageReceipt | None,
        reason_codes: list[str],
    ) -> GatewayUsageResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(
            request,
            status,
            decision,
            reason_codes,
            estimate.estimated_cents if estimate else None,
        )
        response = GatewayUsageResponse(
            request_id=request.request_id,
            status=status,
            decision=decision,
            estimate=estimate,
            receipt_id=receipt.receipt_id if receipt else None,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
