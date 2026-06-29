"""Header-based identity resolution for the Latency Quality Router example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Identity, LatencyQualityRequest


class AuthError(Exception):
    """Authentication or tenant-binding failure with a stable reason code."""

    def __init__(self, reason_code: str) -> None:
        super().__init__(reason_code)
        self.reason_code = reason_code


def resolve_identity(headers: dict[str, str], request: LatencyQualityRequest, required_scope: str) -> Identity:
    """Sequence 05-06 / Gate 1: validate caller identity before routing.

    Purpose: bind the request to tenant, app, user, and scopes before policy,
    cache lookup, route selection, or provider calls.
    """

    authorization = headers.get("Authorization", "")
    if not authorization.startswith("Bearer "):
        raise AuthError("missing_bearer_token")

    tenant_id = headers.get("X-Tenant-Id")
    if tenant_id != request.tenant_id:
        raise AuthError("tenant_header_mismatch")

    app_id = headers.get("X-App-Id")
    if not app_id:
        raise AuthError("missing_app_id")

    scopes = {scope.strip() for scope in headers.get("X-Scopes", "").split(",") if scope.strip()}
    if required_scope not in scopes:
        raise AuthError("missing_required_scope")

    return Identity(tenant_id=tenant_id, app_id=app_id, user_id=request.user_id, scopes=scopes)
