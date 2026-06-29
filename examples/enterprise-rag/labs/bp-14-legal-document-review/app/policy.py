"""Policy checks for legal document review."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import LegalReviewRequest


def evaluate_request(request: LegalReviewRequest) -> list[str]:
    """Sequence 03 / Gate 1: enforce access before clause extraction."""

    reason_codes: list[str] = []
    if request.document.classification not in request.allowed_classifications:
        reason_codes.append("classification_not_allowed")
    if not (set(request.requester_groups) & set(request.document.acl_groups)):
        reason_codes.append("acl_group_not_allowed")
    if not request.require_counsel_review:
        reason_codes.append("counsel_review_required")
    return reason_codes
