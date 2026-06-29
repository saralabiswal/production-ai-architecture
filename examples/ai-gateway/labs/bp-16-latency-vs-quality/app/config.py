"""Default runtime configuration for the Latency Quality Router example.

Purpose: keep route profiles, model routes, tenant policies, and review terms
visible in one file so learners can see which controls are configuration and
which controls are runtime logic.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field

from .schemas import ModelRoute, RouteProfile, TenantPolicy


@dataclass
class RouterConfig:
    """In-memory configuration used by the learning example.

    Production systems would load these values from reviewed route policy,
    tenant policy, provider-health, and evaluation stores.
    """

    policy_version: str
    required_scope: str
    tenant_policies: dict[str, TenantPolicy]
    profiles: dict[str, RouteProfile]
    routes: dict[str, ModelRoute]
    review_terms: set[str] = field(default_factory=set)


def default_config() -> RouterConfig:
    """Build deterministic route, policy, and provider configuration.

    In production, these values should come from reviewed route-policy bundles,
    provider health feeds, evaluation reports, and tenant policy stores. The lab
    keeps them in code so the routing decisions are easy to read.
    """

    # Route profiles answer: "How much quality work should this task receive?"
    #
    # A profile is not a provider. It is a control bundle: latency target,
    # minimum synchronous budget, model route ID, retrieval depth, rerank depth,
    # validation level, and fallback behavior.
    profiles = {
        # Low-latency work: no retrieval, no reranking, schema-only validation,
        # and an empty/degraded result if the fast path cannot complete.
        "interactive_fast": RouteProfile(
            profile_id="interactive_fast",
            task_types={"classification", "autocomplete"},
            risk_tiers={"low", "medium"},
            p95_target_ms=300,
            min_sync_budget_ms=100,
            model_route_id="fast-small",
            retrieval_top_k=0,
            rerank_top_k=0,
            validation_level="schema_only",
            fallback_mode="empty_result",
        ),
        # General interactive work: no retrieval, but stronger validation and a
        # fallback model when the standard route fails.
        "standard": RouteProfile(
            profile_id="standard",
            task_types={"draft", "summary"},
            risk_tiers={"low", "medium"},
            p95_target_ms=3000,
            min_sync_budget_ms=900,
            model_route_id="standard-general",
            retrieval_top_k=0,
            rerank_top_k=0,
            validation_level="schema_and_safety",
            fallback_mode="fallback_model",
        ),
        # Grounded enterprise answers: retrieval and citation/grounding checks
        # are part of the profile because answer quality depends on evidence.
        "grounded_quality": RouteProfile(
            profile_id="grounded_quality",
            task_types={"grounded_answer"},
            risk_tiers={"low", "medium"},
            p95_target_ms=6000,
            min_sync_budget_ms=1800,
            model_route_id="quality-large",
            retrieval_top_k=5,
            rerank_top_k=3,
            validation_level="citations_and_grounding",
            fallback_mode="no_answer",
        ),
        # Deep reasoning work: larger latency budget and model route, with async
        # fallback when the synchronous budget cannot support full quality.
        "deep_reasoning": RouteProfile(
            profile_id="deep_reasoning",
            task_types={"deep_reasoning"},
            risk_tiers={"low", "medium"},
            p95_target_ms=12000,
            min_sync_budget_ms=4000,
            model_route_id="quality-large",
            retrieval_top_k=2,
            rerank_top_k=0,
            validation_level="schema_and_consistency",
            fallback_mode="async",
        ),
        # Regulated work: highest validation depth and review-oriented fallback.
        # High-risk requests should land here even if the caller asks for speed.
        "regulated": RouteProfile(
            profile_id="regulated",
            task_types={"regulated_decision"},
            risk_tiers={"high"},
            p95_target_ms=30000,
            min_sync_budget_ms=30000,
            model_route_id="quality-large",
            retrieval_top_k=8,
            rerank_top_k=5,
            validation_level="policy_citations_and_review",
            fallback_mode="review",
        ),
    }

    # Model routes answer: "Which provider/model endpoint serves a selected
    # profile?" The route carries timeout, cost, health, and fallback metadata.
    routes = {
        "fast-small": ModelRoute(
            route_id="fast-small",
            provider="mock-fast",
            model="mock-small",
            timeout_ms=250,
            quality_score=0.72,
            cost_per_1k_tokens=0.0005,
        ),
        "standard-general": ModelRoute(
            route_id="standard-general",
            provider="mock-standard",
            model="mock-standard",
            timeout_ms=2000,
            quality_score=0.84,
            cost_per_1k_tokens=0.002,
            fallback_route_id="fast-small",
        ),
        "quality-large": ModelRoute(
            route_id="quality-large",
            provider="mock-quality",
            model="mock-large",
            timeout_ms=5000,
            quality_score=0.93,
            cost_per_1k_tokens=0.008,
            fallback_route_id="standard-general",
        ),
    }

    # Tenant policy answers: "What quality tiers and data classifications may
    # this tenant use?" The service checks this before route and provider work.
    tenants = {
        "tnt_demo": TenantPolicy(
            tenant_id="tnt_demo",
            allowed_quality_tiers={"fast", "standard", "premium"},
            allowed_data_classes={"public", "internal", "confidential"},
            monthly_cost_budget_usd=100.0,
            remaining_cost_usd=100.0,
        ),
        "tnt_regulated": TenantPolicy(
            tenant_id="tnt_regulated",
            allowed_quality_tiers={"standard", "premium"},
            allowed_data_classes={"public", "internal", "confidential", "regulated"},
            monthly_cost_budget_usd=250.0,
            remaining_cost_usd=250.0,
        ),
    }

    return RouterConfig(
        policy_version="latency-quality-policy-2026-06",
        required_scope="ai-routing:execute",
        tenant_policies=tenants,
        profiles=profiles,
        routes=routes,
        review_terms={"medical diagnosis", "legal advice", "investment recommendation"},
    )
