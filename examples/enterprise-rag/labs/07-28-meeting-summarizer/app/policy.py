"""Meeting access and scheduling policy."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import SummarizeRequest

VALID_PRIORITIES = {"normal", "bulk"}


def evaluate_request(request: SummarizeRequest) -> list[str]:
    """Sequence 02: validate access and job priority."""

    if request.priority not in VALID_PRIORITIES:
        return ["invalid_priority"]
    if request.tenant_id != request.meeting.tenant_id:
        return ["tenant_mismatch"]
    if not (request.requester_groups & request.meeting.owner_groups):
        return ["meeting_access_denied"]
    return []
