"""Authentication and caller-context resolution for the AI Gateway example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import GatewayRequest, Identity


class AuthError(Exception):
    """Typed auth failure that can be converted into a policy reason code."""

    def __init__(self, reason_code: str):
        """Store the machine-readable failure reason for response/audit output."""

        # Reason codes are intentionally machine-readable because the service
        # returns them in the response and writes them to audit.
        super().__init__(reason_code)
        self.reason_code = reason_code


def resolve_identity(headers: dict[str, str], request: GatewayRequest) -> Identity:
    """Sequence 05-06: validate HTTP headers and build caller identity.

    Purpose: prove the request is associated with a tenant, app, user, and
    scopes before policy, routing, cache lookup, or provider invocation.
    """

    # Read the HTTP identity headers sent by the caller.
    #
    # Example request headers:
    #   Authorization: Bearer test-token
    #   X-Tenant-Id: tnt_demo
    #   X-App-Id: support-console
    #   X-Scopes: organization-ai-gateway:execute
    #
    # The standard library preserves incoming header names, so this helper
    # accepts both canonical and lower-case spellings used by tests/clients.
    auth = headers.get("authorization") or headers.get("Authorization")
    tenant_id = headers.get("x-tenant-id") or headers.get("X-Tenant-Id")
    app_id = headers.get("x-app-id") or headers.get("X-App-Id")
    scopes = headers.get("x-scopes") or headers.get("X-Scopes") or ""

    # Each failure maps to a stable reason code used by `_decision_flow`,
    # response JSON, and audit.
    #
    # Example:
    #   missing Authorization -> "missing_bearer_token"
    #   header tenant != request tenant -> "tenant_mismatch"
    if not auth or not auth.startswith("Bearer "):
        raise AuthError("missing_bearer_token")
    if not tenant_id:
        raise AuthError("missing_tenant_header")
    if tenant_id != request.tenant_id:
        raise AuthError("tenant_mismatch")
    if not app_id:
        raise AuthError("missing_app_header")

    # Convert comma-separated scopes into an immutable set.
    #
    # Example:
    #   "scope_a,scope_b" -> frozenset({"scope_a", "scope_b"})
    #
    # Policy should read scopes, not mutate them during the request.
    return Identity(
        tenant_id=tenant_id,
        app_id=app_id,
        user_id=request.user_id,
        scopes=frozenset(s.strip() for s in scopes.split(",") if s.strip()),
    )
