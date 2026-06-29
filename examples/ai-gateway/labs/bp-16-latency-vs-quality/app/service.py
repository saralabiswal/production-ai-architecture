"""Main orchestration for the Latency Quality Router learning example.

The service layer turns blueprint BP-16 into executable code. It decides whether
a request is allowed, which latency-quality profile should run, how much quality
work fits in the caller's budget, which model route should serve the request,
whether cache or retrieval should be used, and whether validation permits the
answer to return.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict

from .audit import AuditLog
from .auth import AuthError, resolve_identity
from .budget import (
    LatencyBudgetExceeded,
    allocate_execution_depth,
    estimate_cost_usd,
)
from .cache import CachedResponse, ResponseCache
from .config import RouterConfig, default_config
from .policy import evaluate_pre_request
from .profiles import ProfileSelectionError, TaskProfileResolver
from .providers import MockLatencyProvider, ModelProvider, ProviderTimeout
from .retrieval import ContextStore
from .routing import RoutePlanner, RoutingError
from .schemas import (
    LatencyBreakdown,
    LatencyQualityRequest,
    LatencyQualityResponse,
    Observability,
    PolicyDecision,
    QualityResult,
    RouteDecision,
)
from .telemetry import new_trace_id, now_ms
from .validation import ValidationError, validate_output


class LatencyQualityService:
    """Coordinates one request from identity checks to audit logging."""

    def __init__(
        self,
        config: RouterConfig,
        providers: dict[str, ModelProvider],
        cache: ResponseCache | None = None,
        audit_log: AuditLog | None = None,
        context_store: ContextStore | None = None,
    ) -> None:
        """Wire dependencies explicitly so tests can replace each boundary."""

        self.config = config
        self.providers = providers
        self.cache = cache or ResponseCache()
        self.audit_log = audit_log or AuditLog()
        self.context_store = context_store or ContextStore()
        self.profile_resolver = TaskProfileResolver(config)
        self.route_planner = RoutePlanner(config)

    def config_snapshot(self) -> dict:
        """Return non-secret route/profile configuration for the workbench."""

        return {
            "policy_version": self.config.policy_version,
            "required_scope": self.config.required_scope,
            "profiles": [asdict(profile) for profile in self.config.profiles.values()],
            "routes": [asdict(route) for route in self.config.routes.values()],
            "tenants": [
                {
                    "tenant_id": tenant.tenant_id,
                    "allowed_quality_tiers": sorted(tenant.allowed_quality_tiers),
                    "allowed_data_classes": sorted(tenant.allowed_data_classes),
                    "remaining_cost_usd": tenant.remaining_cost_usd,
                }
                for tenant in self.config.tenant_policies.values()
            ],
        }

    def audit_snapshot(self, limit: int = 50) -> list[dict]:
        """Return recent audit events."""

        return self.audit_log.snapshot(limit)

    def handle(self, request: LatencyQualityRequest, headers: dict[str, str]) -> LatencyQualityResponse:
        """Execute the full latency-quality routing control path.

        Read this method top to bottom. It mirrors the architecture gates in
        `docs/blueprints/bp-16-latency-vs-quality.md`.
        """

        trace_id = new_trace_id()
        started_ms = now_ms()
        flow: list[str] = ["request_received"]
        latency = LatencyBreakdown(budget_ms=request.constraints.latency_budget_ms)
        empty_quality = QualityResult(False, False, 0.0, [])
        route_decision: RouteDecision | None = None
        output: dict[str, object] = {}

        # Sequence 05-06 / Gate 1: identity must be trusted before policy,
        # cache, retrieval, or provider calls.
        try:
            identity = resolve_identity(headers, request, self.config.required_scope)
            flow.append("identity_resolved")
        except AuthError as exc:
            decision = PolicyDecision(False, reason_codes=[exc.reason_code], policy_version=self.config.policy_version)
            latency = self._finish_latency(latency, started_ms)
            response = self._response(request, "policy_denied", output, decision, None, latency, empty_quality, trace_id, flow)
            self._audit(request, "policy_denied", decision, None, latency, trace_id)
            return response

        # Sequence 07-08 / Gate 1 continued: deterministic policy can deny or
        # pause review-required requests before the profile resolver runs.
        decision = evaluate_pre_request(request, identity, self.config)
        flow.append("policy_evaluated")
        if not decision.allowed:
            latency = self._finish_latency(latency, started_ms)
            response = self._response(request, "policy_denied", output, decision, None, latency, empty_quality, trace_id, flow)
            self._audit(request, "policy_denied", decision, None, latency, trace_id)
            return response
        if decision.review_required:
            latency = self._finish_latency(latency, started_ms)
            quality = QualityResult(False, False, 0.0, ["review_required_before_model"])
            response = self._response(request, "waiting_review", output, decision, None, latency, quality, trace_id, flow)
            self._audit(request, "review_required", decision, None, latency, trace_id)
            return response

        # Sequence 09-12 / Gates 2 and 3: select a profile and then trim the
        # execution depth if the latency budget cannot support full quality.
        try:
            profile = self.profile_resolver.select_profile(request)
            flow.append(f"profile_selected:{profile.profile_id}")
            depth = allocate_execution_depth(request, profile)
            flow.extend(depth.reason_codes)
        except (ProfileSelectionError, LatencyBudgetExceeded) as exc:
            deny = PolicyDecision(False, reason_codes=[exc.reason_code], policy_version=self.config.policy_version)
            latency = self._finish_latency(latency, started_ms)
            response = self._response(request, "policy_denied", output, deny, None, latency, empty_quality, trace_id, flow)
            self._audit(request, "policy_denied", deny, None, latency, trace_id)
            return response

        if depth.async_required:
            route_decision = RouteDecision(
                profile_id=profile.profile_id,
                model_route=profile.model_route_id,
                retrieval_top_k=depth.retrieval_top_k,
                rerank_top_k=depth.rerank_top_k,
                validation_level=depth.validation_level,
                reason_codes=depth.reason_codes,
                async_required=True,
            )
            latency = self._finish_latency(latency, started_ms)
            output = {"message": "Request accepted for asynchronous high-quality processing."}
            quality = QualityResult(False, False, 0.0, ["async_quality_pending"])
            response = self._response(request, "async_queued", output, decision, route_decision, latency, quality, trace_id, flow)
            self._audit(request, "async_queued", decision, route_decision, latency, trace_id, output)
            return response

        # Sequence 13-14 / Gate 4: choose the provider/model route.
        try:
            route = self.route_planner.select_route(profile, depth.model_route_override)
            route_decision = RouteDecision(
                profile_id=profile.profile_id,
                model_route=route.route_id,
                retrieval_top_k=depth.retrieval_top_k,
                rerank_top_k=depth.rerank_top_k,
                validation_level=depth.validation_level,
                reason_codes=depth.reason_codes,
            )
            flow.append(f"route_selected:{route.route_id}")
        except RoutingError as exc:
            deny = PolicyDecision(False, reason_codes=[exc.reason_code], policy_version=self.config.policy_version)
            latency = self._finish_latency(latency, started_ms)
            response = self._response(request, "policy_denied", output, deny, route_decision, latency, empty_quality, trace_id, flow)
            self._audit(request, "policy_denied", deny, route_decision, latency, trace_id)
            return response

        # Sequence 15-16 / Gate 5: tenant/profile/model/policy-scoped cache.
        cache_key = self.cache.key(request, identity, route, route_decision, self.config.policy_version)
        if request.constraints.cache_mode in {"read", "read_write"}:
            cached = self.cache.get(cache_key)
            if cached:
                flow.append("cache_hit")
                latency = self._finish_latency(LatencyBreakdown(request.constraints.latency_budget_ms, cache_ms=3), started_ms)
                quality = QualityResult(
                    citations_required=bool(cached.citations),
                    grounding_checked=bool(cached.citations),
                    confidence=cached.confidence,
                    reason_codes=["served_from_cache"],
                )
                response = self._response(
                    request,
                    "completed",
                    cached.output,
                    decision,
                    route_decision,
                    latency,
                    quality,
                    trace_id,
                    flow,
                    cached=True,
                )
                self._audit(request, "completed_cache_hit", decision, route_decision, latency, trace_id, cached.output)
                return response

        # Sequence 17-22 / Gates 5 and 6: retrieve context, call provider, and
        # validate output before returning it.
        contexts, retrieval_ms = self.context_store.retrieve(request.task.content, route_decision.retrieval_top_k)
        latency = LatencyBreakdown(request.constraints.latency_budget_ms, retrieval_ms=retrieval_ms)
        if contexts:
            flow.append(f"context_retrieved:{len(contexts)}")
        else:
            flow.append("context_skipped")

        provider = self.providers[route.provider]
        status = "completed"
        degraded_reason = None
        try:
            provider_result = provider.generate(request, route, contexts)
        except ProviderTimeout:
            flow.append("provider_timeout")
            if not request.constraints.allow_degraded:
                failed = PolicyDecision(False, reason_codes=["provider_timeout"], policy_version=self.config.policy_version)
                latency = self._finish_latency(latency, started_ms)
                response = self._response(request, "failed", output, failed, route_decision, latency, empty_quality, trace_id, flow)
                self._audit(request, "failed", failed, route_decision, latency, trace_id)
                return response
            fallback = self.route_planner.fallback_route(route)
            if fallback is None:
                failed = PolicyDecision(False, reason_codes=["fallback_not_available"], policy_version=self.config.policy_version)
                latency = self._finish_latency(latency, started_ms)
                response = self._response(request, "failed", output, failed, route_decision, latency, empty_quality, trace_id, flow)
                self._audit(request, "failed", failed, route_decision, latency, trace_id)
                return response
            route = fallback
            route_decision = RouteDecision(
                profile_id=profile.profile_id,
                model_route=route.route_id,
                retrieval_top_k=0,
                rerank_top_k=0,
                validation_level="schema_only",
                reason_codes=[*depth.reason_codes, "fallback_route_used"],
            )
            contexts = []
            provider_result = self.providers[route.provider].generate(request, route, contexts)
            status = "degraded"
            degraded_reason = "primary_provider_timeout"
            flow.append(f"fallback_route_selected:{route.route_id}")

        latency = LatencyBreakdown(
            request.constraints.latency_budget_ms,
            retrieval_ms=latency.retrieval_ms,
            model_ms=provider_result.latency_ms,
        )
        output = {
            "text": provider_result.text,
            "citations": provider_result.citations,
            "estimated_cost_usd": estimate_cost_usd(
                provider_result.input_tokens,
                provider_result.output_tokens,
                route.cost_per_1k_tokens,
            ),
        }

        try:
            quality = validate_output(provider_result, route_decision, contexts)
            flow.append("output_validated")
        except ValidationError as exc:
            failed = PolicyDecision(False, reason_codes=[exc.reason_code], policy_version=self.config.policy_version)
            latency = self._finish_latency(LatencyBreakdown(latency.budget_ms, retrieval_ms=latency.retrieval_ms, model_ms=latency.model_ms, validation_ms=15), started_ms)
            quality = QualityResult("citations" in route_decision.validation_level, False, provider_result.confidence, [exc.reason_code])
            response = self._response(request, "failed", output, failed, route_decision, latency, quality, trace_id, flow)
            self._audit(request, "failed", failed, route_decision, latency, trace_id, output)
            return response

        latency = self._finish_latency(
            LatencyBreakdown(
                latency.budget_ms,
                retrieval_ms=latency.retrieval_ms,
                model_ms=latency.model_ms,
                validation_ms=15,
            ),
            started_ms,
        )

        if "degraded_fast_route" in route_decision.reason_codes and status == "completed":
            status = "degraded"
            degraded_reason = "latency_budget_reduced_quality"

        response = self._response(
            request,
            status,
            output,
            decision,
            route_decision,
            latency,
            quality,
            trace_id,
            flow,
            degraded_reason=degraded_reason,
        )
        if status == "completed" and request.constraints.cache_mode in {"write", "read_write"}:
            self.cache.set(cache_key, CachedResponse(output, provider_result.confidence, provider_result.citations))
            flow.append("cache_written")
        self._audit(request, status, decision, route_decision, latency, trace_id, output)
        return response

    def _finish_latency(self, latency: LatencyBreakdown, started_ms: int) -> LatencyBreakdown:
        """Set actual latency while preserving deterministic stage timings."""

        measured = max(1, now_ms() - started_ms)
        stage_total = latency.cache_ms + latency.retrieval_ms + latency.model_ms + latency.validation_ms
        return LatencyBreakdown(
            budget_ms=latency.budget_ms,
            actual_ms=max(measured, stage_total),
            cache_ms=latency.cache_ms,
            retrieval_ms=latency.retrieval_ms,
            model_ms=latency.model_ms,
            validation_ms=latency.validation_ms,
        )

    def _response(
        self,
        request: LatencyQualityRequest,
        status: str,
        output: dict[str, object],
        policy_decision: PolicyDecision,
        route_decision: RouteDecision | None,
        latency: LatencyBreakdown,
        quality: QualityResult,
        trace_id: str,
        flow: list[str],
        *,
        cached: bool = False,
        degraded_reason: str | None = None,
    ) -> LatencyQualityResponse:
        """Build one stable response shape for every terminal path."""

        return LatencyQualityResponse(
            request_id=request.request_id,
            status=status,
            output=dict(output),
            policy_decision=policy_decision,
            route_decision=route_decision,
            latency=latency,
            quality=quality,
            observability=Observability(trace_id, self.config.policy_version, list(flow)),
            cached=cached,
            degraded_reason=degraded_reason,
        )

    def _audit(
        self,
        request: LatencyQualityRequest,
        action: str,
        decision: PolicyDecision,
        route_decision: RouteDecision | None,
        latency: LatencyBreakdown,
        trace_id: str,
        output: dict[str, object] | None = None,
    ) -> None:
        """Write audit evidence through the audit boundary."""

        self.audit_log.write(request, action, decision, route_decision, latency, trace_id, output)


def create_default_service() -> LatencyQualityService:
    """Create the default service used by the HTTP workbench."""

    config = default_config()
    providers = {
        "mock-fast": MockLatencyProvider("mock-fast"),
        "mock-standard": MockLatencyProvider("mock-standard"),
        "mock-quality": MockLatencyProvider("mock-quality"),
    }
    return LatencyQualityService(config=config, providers=providers)
