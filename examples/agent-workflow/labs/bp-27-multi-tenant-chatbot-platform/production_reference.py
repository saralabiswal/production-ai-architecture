"""Production reference sketch for a multi-tenant chatbot platform."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class TenantConfigService(Protocol):
    def get_config(self, tenant_id: str) -> dict:
        """Return tenant bot settings, channels, model routes, tools, and quotas."""


class TenantPolicyEngine(Protocol):
    def evaluate(self, request_context: dict, tenant_config: dict) -> dict:
        """Return allow/deny decision for tenant, channel, tool, and model access."""


class TenantKnowledgeIndex(Protocol):
    def search(self, tenant_id: str, query: str, filters: dict) -> list[dict]:
        """Search tenant-owned knowledge only."""


class TenantQuotaService(Protocol):
    def reserve(self, tenant_id: str, usage: dict) -> dict:
        """Reserve rate, message, token, or cost budget for one tenant."""


class ChatbotAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist tenant, policy, quota, knowledge, response, and trace evidence."""


# Production path:
# 1. Authenticate caller and resolve tenant.
# 2. Load tenant configuration.
# 3. Enforce channel, model, tool, and data policy.
# 4. Reserve tenant quota.
# 5. Retrieve tenant-scoped knowledge.
# 6. Compose tenant-branded response.
# 7. Emit metrics and audit evidence with tenant ID.
