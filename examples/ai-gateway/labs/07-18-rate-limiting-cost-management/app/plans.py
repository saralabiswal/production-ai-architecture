"""Tenant plan repository for the lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import TenantPlan


class TenantPlanRepository:
    """Return rate and budget limits by tenant."""

    def __init__(self) -> None:
        self._plans = {
            "tenant_demo": TenantPlan(
                tenant_id="tenant_demo",
                requests_per_minute=2,
                daily_budget_cents=50,
                model_price_per_1k_tokens_cents={"mock-small": 10, "mock-large": 40},
            ),
            "tenant_low_budget": TenantPlan(
                tenant_id="tenant_low_budget",
                requests_per_minute=5,
                daily_budget_cents=1,
                model_price_per_1k_tokens_cents={"mock-large": 40},
            ),
        }

    def get(self, tenant_id: str) -> TenantPlan | None:
        """Sequence 02: load the tenant's configured limits."""

        return self._plans.get(tenant_id)
