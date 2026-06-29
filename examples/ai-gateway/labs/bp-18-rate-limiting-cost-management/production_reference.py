"""Production reference sketch for AI API rate limiting and cost management."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class TenantPlanService(Protocol):
    def get_plan(self, tenant_id: str) -> dict:
        """Return rate limits, budgets, model allowlists, and pricing rules."""


class DistributedRateLimiter(Protocol):
    def reserve(self, key: str, limit: int, window_seconds: int) -> dict:
        """Atomically reserve one request or return retry-after metadata."""


class PricingService(Protocol):
    def estimate(self, request: dict) -> dict:
        """Estimate input tokens, output tokens, and cost for the selected model."""

    def reconcile(self, request_id: str, actual_usage: dict) -> None:
        """Reconcile estimated spend with provider-reported usage."""


class BudgetService(Protocol):
    def reserve(self, tenant_id: str, estimated_cents: int) -> dict:
        """Atomically reserve spend before the provider call."""


class UsageAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist rate, cost, reservation, reconciliation, and override evidence."""


# Production path:
# 1. Load tenant plan and pricing version.
# 2. Apply tenant/app/user/route/model rate limits.
# 3. Estimate model cost before provider access.
# 4. Atomically reserve tenant budget.
# 5. Call provider only after rate and budget gates pass.
# 6. Reconcile actual provider usage against reservation.
# 7. Emit metrics and audit evidence.
