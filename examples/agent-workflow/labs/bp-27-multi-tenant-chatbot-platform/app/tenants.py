"""Tenant configuration and quota state."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import TenantConfig


class TenantRegistry:
    """Return tenant-specific chatbot configuration."""

    def __init__(self) -> None:
        self.configs = {
            "tenant_retail": TenantConfig("tenant_retail", "Retail Assist", True, {"web", "sms"}, 2),
            "tenant_bank": TenantConfig("tenant_bank", "Bank Assist", True, {"web"}, 2),
            "tenant_disabled": TenantConfig("tenant_disabled", "Disabled Assist", False, {"web"}, 2),
        }

    def get(self, tenant_id: str) -> TenantConfig | None:
        """Sequence 02: load tenant config before any tenant data access."""

        return self.configs.get(tenant_id)


class MessageQuota:
    """Track tenant message usage for the lab."""

    def __init__(self) -> None:
        self.usage: dict[str, int] = {}

    def reserve(self, tenant_id: str, quota: int) -> bool:
        """Sequence 04: reserve one tenant message if quota remains."""

        used = self.usage.get(tenant_id, 0)
        if used >= quota:
            return False
        self.usage[tenant_id] = used + 1
        return True
