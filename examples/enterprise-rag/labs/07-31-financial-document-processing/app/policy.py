"""Access and classification policy."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ProcessingRequest

ALLOWED_CLASSIFICATIONS = {"confidential", "restricted"}


def evaluate_request(request: ProcessingRequest) -> list[str]:
    """Sequence 02: validate tenant, classification, and access groups."""

    if request.tenant_id != request.document.tenant_id:
        return ["tenant_mismatch"]
    if request.document.classification not in ALLOWED_CLASSIFICATIONS:
        return ["unsupported_classification"]
    if not (request.requester_groups & request.document.access_groups):
        return ["document_access_denied"]
    return []
