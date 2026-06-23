"""Deterministic policy checks for the AI Gateway example.

Purpose: policy code decides whether the gateway may call a provider, must
route the request to review, or must reject the request before any model call.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .config import GatewayConfig
from .schemas import GatewayRequest, Identity, PolicyDecision

# Minimal PII detector used by the learning example. A production gateway would
# delegate this to a stronger classifier or DLP service.
SSN_PATTERN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def evaluate_pre_request(
    request: GatewayRequest,
    identity: Identity,
    config: GatewayConfig,
) -> PolicyDecision:
    """Sequence 07-08: enforce pre-provider policy.

    Purpose: reject or hold risky requests before any content leaves the
    gateway for a provider. This function is deterministic and auditable.
    """

    reason_codes: list[str] = []
    risk_tier = "low"

    # Scope check: the caller must be authorized to use the shared gateway.
    #
    # Example:
    #   required_scope = "organization-ai-gateway:execute"
    #   identity.scopes = {"organization-ai-gateway:execute"}
    #   result -> pass
    if config.required_scope not in identity.scopes:
        return PolicyDecision(False, reason_codes=["missing_required_scope"])

    # Tenant check: every request must map to a known tenant policy.
    #
    # Example:
    #   request.tenant_id = "tnt_demo"
    #   config.tenant_policies["tnt_demo"] exists
    #   result -> pass
    tenant_policy = config.tenant_policies.get(request.tenant_id)
    if tenant_policy is None:
        return PolicyDecision(False, reason_codes=["unknown_tenant"])

    # Tier check: tenants can be restricted to cheaper or lower-risk routes.
    #
    # Example:
    #   tenant_policy.allowed_quality_tiers = {"standard"}
    #   request.options.quality_tier = "premium"
    #   result -> "quality_tier_not_allowed"
    if request.options.quality_tier not in tenant_policy.allowed_quality_tiers:
        return PolicyDecision(False, reason_codes=["quality_tier_not_allowed"])

    # Model check: direct model requests still have to respect tenant allowlists.
    #
    # Example:
    #   requested_model = "mock-large"
    #   allowed_models = {"mock-small"}
    #   result -> "model_not_allowed"
    if (
        request.options.requested_model
        and request.options.requested_model not in tenant_policy.allowed_models
    ):
        return PolicyDecision(False, reason_codes=["model_not_allowed"])

    # Content checks inspect both the task and supporting content because either
    # field could contain blocked or review-worthy instructions.
    #
    # Example:
    #   task = "summarize"
    #   content = "contains blocked phrase"
    #   text = "summarize\ncontains blocked phrase"
    text = f"{request.input.task}\n{request.input.content}".lower()
    if any(term in text for term in config.blocked_terms):
        return PolicyDecision(False, reason_codes=["blocked_content"])

    # Review terms represent high-impact work where the gateway should pause
    # before provider execution instead of returning an automatic answer.
    #
    # Example:
    #   text contains "medical diagnosis"
    #   result -> allowed=True, review_required=True
    if any(term in text for term in config.review_terms):
        reason_codes.append("human_review_required")
        risk_tier = "high"

    # Personally Identifiable Information does not block this demo request by
    # itself, but it raises risk and leaves an explicit reason code in the
    # response/audit trail.
    #
    # Example:
    #   text contains "123-45-6789"
    #   result -> reason_codes includes "pii_detected"
    if SSN_PATTERN.search(text):
        reason_codes.append("pii_detected")
        risk_tier = "medium" if risk_tier == "low" else risk_tier

    return PolicyDecision(
        allowed=True,
        review_required="human_review_required" in reason_codes,
        reason_codes=reason_codes,
        risk_tier=risk_tier,
    )


def evaluate_post_response(text: str) -> PolicyDecision:
    """Sequence 19-20: validate provider output before returning it.

    Purpose: post-response policy catches provider-side failures or unsafe
    output. The MVP only checks for empty text, but the hook mirrors where
    moderation, schema validation, or DLP would run in production.
    """

    # Empty output usually means the provider failed, timed out, or returned a
    # response shape the adapter could not normalize. The gateway fails this
    # response instead of returning a blank answer to the caller.
    if not text.strip():
        return PolicyDecision(False, reason_codes=["empty_provider_response"])
    return PolicyDecision(True)
