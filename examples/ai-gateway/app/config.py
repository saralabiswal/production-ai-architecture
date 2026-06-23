"""Static gateway configuration for the AI Gateway learning example.

Purpose: keep route definitions, tenant policies, and policy vocabulary in one
place so the rest of the example can focus on the runtime control path.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field

from .schemas import Route


@dataclass
class TenantPolicy:
    """Per-tenant limits and allowlists enforced before provider calls."""

    allowed_models: set[str]
    allowed_quality_tiers: set[str]
    remaining_tokens: int
    monthly_token_budget: int


@dataclass
class GatewayConfig:
    """Complete configuration snapshot consumed by the gateway service."""

    policy_version: str
    routes: dict[str, Route]
    tenant_policies: dict[str, TenantPolicy]
    required_scope: str = "organization-ai-gateway:execute"
    blocked_terms: set[str] = field(
        default_factory=lambda: {"exfiltrate", "secret key", "bypass policy"}
    )
    review_terms: set[str] = field(
        default_factory=lambda: {
            "medical diagnosis",
            "hiring decision",
            "legal advice",
            "delete production",
            "wire transfer",
        }
    )


def default_config() -> GatewayConfig:
    """Build the default local configuration used by the workbench.

    Purpose: model realistic controls without requiring config files, databases,
    or secret stores. Tests and the browser demo both start from this config.
    """

    # Routes are keyed by quality tier for normal selection. The same table also
    # contains the named fallback route used when the primary provider fails.
    routes = {
        "fast": Route(
            route_id="fast",
            provider="mock-primary",
            model="mock-small",
            quality_tier="fast",
            timeout_ms=2_000,
            fallback_route_id="fallback",
            input_cost_per_1k=0.0001,
            output_cost_per_1k=0.0002,
        ),
        "standard": Route(
            route_id="standard",
            provider="mock-primary",
            model="mock-standard",
            quality_tier="standard",
            timeout_ms=12_000,
            fallback_route_id="fallback",
            input_cost_per_1k=0.0005,
            output_cost_per_1k=0.0010,
        ),
        "premium": Route(
            route_id="premium",
            provider="mock-primary",
            model="mock-large",
            quality_tier="premium",
            timeout_ms=20_000,
            fallback_route_id="standard",
            input_cost_per_1k=0.0020,
            output_cost_per_1k=0.0040,
        ),
        "fallback": Route(
            route_id="fallback",
            provider="mock-fallback",
            model="mock-safe",
            quality_tier="standard",
            timeout_ms=8_000,
            input_cost_per_1k=0.0008,
            output_cost_per_1k=0.0016,
        ),
    }

    # Tenant policies demonstrate two common cases:
    # - `tnt_demo` can use every route/model.
    # - `tnt_restricted` cannot use premium quality or the large model.
    tenant_policies = {
        "tnt_demo": TenantPolicy(
            allowed_models={"mock-small", "mock-standard", "mock-large", "mock-safe"},
            allowed_quality_tiers={"fast", "standard", "premium"},
            remaining_tokens=1_000_000,
            monthly_token_budget=1_000_000,
        ),
        "tnt_restricted": TenantPolicy(
            allowed_models={"mock-small", "mock-standard", "mock-safe"},
            allowed_quality_tiers={"fast", "standard"},
            remaining_tokens=250_000,
            monthly_token_budget=250_000,
        ),
    }

    # The policy version is part of cache keys and response observability so
    # readers can see how governance changes invalidate old responses.
    return GatewayConfig(
        policy_version="policy_2026_01",
        routes=routes,
        tenant_policies=tenant_policies,
    )
