"""Tenant and channel policy."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ChatRequest, TenantConfig


def evaluate_request(request: ChatRequest, config: TenantConfig | None) -> list[str]:
    """Sequence 03: enforce tenant platform policy."""

    if config is None:
        return ["unknown_tenant"]
    if not config.enabled:
        return ["tenant_disabled"]
    if request.channel not in config.allowed_channels:
        return ["channel_not_allowed"]
    return []
