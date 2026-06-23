"""Budget ledger for pre-provider cost reservations."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import UsageReceipt


class BudgetLedger:
    """Track daily budget reservations by tenant."""

    def __init__(self) -> None:
        self._spent_cents: dict[str, int] = {}
        self.receipts: list[UsageReceipt] = []

    def remaining(self, tenant_id: str, daily_budget_cents: int) -> int:
        """Return budget left after prior reservations."""

        return daily_budget_cents - self._spent_cents.get(tenant_id, 0)

    def reserve(self, tenant_id: str, request_id: str, daily_budget_cents: int, estimated_cents: int) -> UsageReceipt | None:
        """Sequence 05: reserve estimated spend before the provider call."""

        remaining = self.remaining(tenant_id, daily_budget_cents)
        if estimated_cents > remaining:
            return None
        self._spent_cents[tenant_id] = self._spent_cents.get(tenant_id, 0) + estimated_cents
        receipt = UsageReceipt(
            receipt_id=f"receipt_{len(self.receipts) + 1}",
            request_id=request_id,
            tenant_id=tenant_id,
            estimated_cents=estimated_cents,
            remaining_budget_cents=self.remaining(tenant_id, daily_budget_cents),
        )
        self.receipts.append(receipt)
        return receipt
