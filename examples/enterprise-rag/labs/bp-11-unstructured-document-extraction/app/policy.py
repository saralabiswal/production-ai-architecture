"""Request policy for unstructured document extraction."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ExtractionRequest

SUPPORTED_SCHEMAS = {"invoice", "contract", "receipt"}


def evaluate_request(request: ExtractionRequest) -> list[str]:
    """Sequence 03 / Gate 1: validate access and extraction request shape."""

    reason_codes: list[str] = []
    if request.target_schema not in SUPPORTED_SCHEMAS:
        reason_codes.append("unsupported_schema")
    if request.document.classification not in request.allowed_classifications:
        reason_codes.append("classification_not_allowed")
    if not (set(request.requester_groups) & set(request.document.acl_groups)):
        reason_codes.append("acl_group_not_allowed")
    if request.min_confidence < 0 or request.min_confidence > 1:
        reason_codes.append("invalid_confidence_threshold")
    return reason_codes
