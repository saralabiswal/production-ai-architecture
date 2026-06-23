"""Deterministic policy checks for the customer support chatbot lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import PolicyDecision, SupportRequest, ToolAction


BLOCKED_TERMS = {"password", "credit card", "ssn", "social security", "api key"}
HANDOFF_TERMS = {"lawsuit", "legal action", "chargeback", "angry", "manager", "human"}
HIGH_RISK_INTENTS = {"refund_exception", "account_closure"}


def evaluate_request(request: SupportRequest) -> PolicyDecision:
    """Sequence 04 / Gate 1: apply policy before intent and tool work.

    Purpose: secrets and high-risk support situations must not be routed only by
    model or intent output. Deterministic policy stops or escalates them early.
    """

    lowered = request.message.lower()
    matched_blocked = sorted(term for term in BLOCKED_TERMS if term in lowered)
    if matched_blocked:
        return PolicyDecision(
            allowed=False,
            reason_codes=["sensitive_data_detected"],
            risk_tier="high",
        )

    matched_handoff = sorted(term for term in HANDOFF_TERMS if term in lowered)
    if matched_handoff:
        return PolicyDecision(
            allowed=True,
            handoff_required=True,
            reason_codes=["human_handoff_requested"],
            risk_tier="high",
        )

    return PolicyDecision(allowed=True)


def evaluate_action(request: SupportRequest, action: ToolAction | None, intent: str) -> PolicyDecision:
    """Sequence 11 / Gate 4: check proposed support action before execution.

    Purpose: the bot may propose a refund, ticket, or status lookup, but policy
    decides whether that side effect is allowed for this customer and message.
    """

    if action is None:
        return PolicyDecision(allowed=True)

    reason_codes: list[str] = []
    handoff_required = action.requires_review or intent in HIGH_RISK_INTENTS

    if action.requires_authentication and not request.authenticated:
        reason_codes.append("authentication_required")
        handoff_required = True

    if action.tool_name == "start_refund" and request.customer_tier == "standard":
        # Standard-tier refunds are not denied, but the lab routes them to
        # review because payment/refund operations are high-impact.
        reason_codes.append("refund_review_required")
        handoff_required = True

    if handoff_required:
        return PolicyDecision(
            allowed=True,
            handoff_required=True,
            reason_codes=sorted(set(reason_codes or ["human_handoff_required"])),
            risk_tier="high",
        )

    return PolicyDecision(allowed=True)
