"""Request and action policy for the Email Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import EmailMessage, EmailRequest, IntentResult, PolicyDecision, ToolAction


SENSITIVE_TERMS = {"ssn", "social security", "password", "wire transfer", "legal notice", "subpoena"}


def evaluate_request(request: EmailRequest, message: EmailMessage | None) -> PolicyDecision:
    """Sequence 04 / Gate 1: validate request before intent or tool work."""

    if message is None:
        return PolicyDecision(False, reason_codes=["message_not_found"])
    if request.requested_action not in {"assist", "draft_reply", "triage"}:
        return PolicyDecision(False, reason_codes=["unsupported_requested_action"])
    if request.allow_external_send:
        return PolicyDecision(False, review_required=True, reason_codes=["external_send_not_allowed"])

    text = f"{message.subject} {message.body}".lower()
    if any(term in text for term in ["ssn", "social security", "password"]):
        return PolicyDecision(False, review_required=True, reason_codes=["sensitive_data_detected"])

    return PolicyDecision(True)


def evaluate_action(
    request: EmailRequest,
    message: EmailMessage,
    intent: IntentResult,
    action: ToolAction | None,
) -> PolicyDecision:
    """Sequence 10 / Gate 3: approve or route proposed side effects.

    Purpose: generating a draft is low risk; sending email, paying invoices, or
    handling legal/financial requests requires human review.
    """

    if intent.intent == "sensitive_request":
        return PolicyDecision(False, review_required=True, reason_codes=["sensitive_request_requires_review"])

    if action is None:
        return PolicyDecision(True)

    if action.tool_name not in request.user.allowed_actions:
        return PolicyDecision(False, reason_codes=["tool_not_allowed"])

    text = f"{message.subject} {message.body}".lower()
    if any(term in text for term in SENSITIVE_TERMS):
        return PolicyDecision(False, review_required=True, reason_codes=["action_requires_review"])

    if action.requires_review:
        return PolicyDecision(False, review_required=True, reason_codes=["tool_requires_review"])

    return PolicyDecision(True)
