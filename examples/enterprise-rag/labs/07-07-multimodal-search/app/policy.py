"""Request and access policy for the Multi-modal Search lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import SearchAsset, SearchQuery, UserContext

SUPPORTED_MODALITIES = {"text", "image", "audio", "video"}


def evaluate_query(query: SearchQuery) -> list[str]:
    """Sequence 04: block malformed requests before search work starts.

    Purpose: request policy is the first protection boundary. If the query is
    empty, the modality is unsupported, or the caller asks for an unreasonable
    result count, the service should stop before index scoring.
    """

    reason_codes: list[str] = []
    if not query.query.strip():
        reason_codes.append("empty_query")
    if query.top_k < 1 or query.top_k > 20:
        reason_codes.append("invalid_top_k")

    unsupported = sorted(set(query.modalities) - SUPPORTED_MODALITIES)
    if unsupported:
        reason_codes.append("unsupported_modality")

    return reason_codes


def metadata_matches(asset: SearchAsset, filters: dict[str, str]) -> bool:
    """Return True when the asset satisfies every requested metadata filter."""

    for key, expected in filters.items():
        if asset.metadata.get(key) != expected:
            return False
    return True


def user_can_access(asset: SearchAsset, user: UserContext) -> bool:
    """Sequence 08: enforce groups and classification before returning a hit.

    Purpose: access control is not a ranking feature. It is a hard boundary.
    Matching content still must be hidden when the user's groups or allowed
    classifications do not permit it.
    """

    has_group = bool(set(user.groups) & set(asset.acl_groups))
    has_classification = asset.classification in user.allowed_classifications
    return has_group and has_classification
