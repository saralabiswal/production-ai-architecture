"""Main orchestration for failover and fallback strategies."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .config import RouteTable
from .health import ProviderHealth
from .provider import DeterministicProvider, ProviderError
from .schemas import FailoverRequest, FailoverResponse, ProviderAttempt, Route


class FailoverFallbackService:
    """Route a request through primary provider and optional fallback."""

    def __init__(
        self,
        routes: RouteTable | None = None,
        health: ProviderHealth | None = None,
        providers: dict[str, DeterministicProvider] | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.routes = routes or RouteTable()
        self.health = health or ProviderHealth()
        self.providers = providers or {
            "provider_a": DeterministicProvider("provider_a", {"fail-primary"}),
            "provider_b": DeterministicProvider("provider_b", {"fail-fallback"}),
        }
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, FailoverResponse] = {}

    def handle(self, request: FailoverRequest) -> FailoverResponse:
        """Sequence 01-09: try primary route and degrade to fallback when allowed."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        route = self.routes.get(request.route_id)
        if not route:
            return self._finish(request, "policy_denied", "", None, [], ["unknown_route"])

        attempts: list[ProviderAttempt] = []
        primary = self._try_route(request, route, attempts)
        if primary:
            return self._finish(request, "completed", primary.text, route.route_id, attempts, ["primary_succeeded"])

        fallback = self.routes.fallback_for(route)
        if not request.allow_degraded:
            return self._finish(request, "provider_failed", "", None, attempts, ["degraded_not_allowed"])
        if not fallback:
            return self._finish(request, "provider_failed", "", None, attempts, ["no_fallback_route"])

        fallback_result = self._try_route(request, fallback, attempts)
        if fallback_result:
            return self._finish(
                request,
                "degraded",
                fallback_result.text,
                fallback.route_id,
                attempts,
                ["primary_failed", "fallback_succeeded"],
            )
        return self._finish(request, "provider_failed", "", None, attempts, ["all_routes_failed"])

    def _try_route(self, request: FailoverRequest, route: Route, attempts: list[ProviderAttempt]):
        """Try one route, recording health skips, failures, and successes."""

        if not self.health.can_call(route.provider_id):
            attempts.append(ProviderAttempt(route.route_id, route.provider_id, "skipped", "provider_unhealthy_or_circuit_open"))
            return None
        provider = self.providers[route.provider_id]
        try:
            result = provider.generate(request, route)
        except ProviderError as exc:
            self.health.record_failure(route.provider_id)
            attempts.append(ProviderAttempt(route.route_id, route.provider_id, "failed", str(exc)))
            return None
        self.health.record_success(route.provider_id)
        attempts.append(ProviderAttempt(route.route_id, route.provider_id, "succeeded"))
        return result

    def _finish(
        self,
        request: FailoverRequest,
        status: str,
        text: str,
        served_route_id: str | None,
        attempts: list[ProviderAttempt],
        reason_codes: list[str],
    ) -> FailoverResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, served_route_id, attempts, reason_codes)
        response = FailoverResponse(
            request_id=request.request_id,
            status=status,
            text=text,
            served_route_id=served_route_id,
            attempts=list(attempts),
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
