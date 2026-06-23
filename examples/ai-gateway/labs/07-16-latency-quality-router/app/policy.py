"""Policy checks for latency-quality routing."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .config import RouterConfig
from .schemas import Identity, LatencyQualityRequest, PolicyDecision


def evaluate_pre_request(
    request: LatencyQualityRequest,
    identity: Identity,
    config: RouterConfig,
) -> PolicyDecision:
    """Sequence 07-08 / Gate 1: authorize request before route selection.

    Purpose: deterministic policy decides whether the request can proceed,
    must pause for review, or should be denied before any provider call.
    """

    tenant_policy = config.tenant_policies.get(identity.tenant_id)
    if tenant_policy is None:
        return PolicyDecision(False, reason_codes=["unknown_tenant"], policy_version=config.policy_version)

    if request.constraints.quality_tier not in tenant_policy.allowed_quality_tiers:
        return PolicyDecision(
            False,
            reason_codes=["quality_tier_not_allowed"],
            policy_version=config.policy_version,
        )

    if request.risk.data_classification not in tenant_policy.allowed_data_classes:
        return PolicyDecision(
            False,
            reason_codes=["data_classification_not_allowed"],
            policy_version=config.policy_version,
        )

    lowered = f"{request.task.type}\n{request.task.content}".lower()
    if request.risk.tier == "high" or request.task.type == "regulated_decision":
        return PolicyDecision(
            True,
            review_required=True,
            reason_codes=["human_review_required", "high_risk_route"],
            policy_version=config.policy_version,
        )

    if any(term in lowered for term in config.review_terms):
        return PolicyDecision(
            True,
            review_required=True,
            reason_codes=["human_review_required"],
            policy_version=config.policy_version,
        )

    return PolicyDecision(True, reason_codes=["policy_allowed"], policy_version=config.policy_version)
