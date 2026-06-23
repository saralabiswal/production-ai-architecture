"""Core gateway orchestration for the AI Gateway learning example.

The service layer is where the architecture becomes executable code. The HTTP
handler parses a request and then hands it to `GatewayService.handle`; this file
decides whether the request is allowed, which model route should be used,
whether a cached response can be returned, how provider fallback works, and
what gets written to audit.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict

from .audit import AuditEvent, AuditLog, hash_payload
from .auth import AuthError, resolve_identity
from .budget import BudgetExceeded, check_budget, consume_budget, estimate_cost, estimate_request_tokens
from .cache import CachedValue, ResponseCache
from .config import GatewayConfig, default_config
from .policy import evaluate_post_response, evaluate_pre_request
from .providers import MockProvider, ModelProvider, ProviderError
from .routing import RoutePlanner, RoutingError
from .schemas import GatewayRequest, GatewayResponse, PolicyDecision, Route, Usage
from .telemetry import new_trace_id, now_ms


class GatewayService:
    """Coordinates one gateway request from identity checks to audit logging.

    A production gateway usually has many infrastructure concerns around this
    flow: distributed stores, provider SDKs, async queues, metrics exporters,
    and external policy engines. This example keeps those dependencies in small
    local modules so the request path stays easy to study.
    """

    def __init__(
        self,
        config: GatewayConfig,
        providers: dict[str, ModelProvider],
        cache: ResponseCache | None = None,
        audit_log: AuditLog | None = None,
    ) -> None:
        """Wire the service to config, providers, cache, audit, and routing.

        Purpose: keep dependencies explicit so tests can replace providers,
        cache, or audit storage without changing the gateway control flow.
        """

        self.config = config
        self.providers = providers
        self.cache = cache or ResponseCache()
        self.audit_log = audit_log or AuditLog()
        self.route_planner = RoutePlanner(config)

    def config_snapshot(self) -> dict:
        """Return non-secret runtime configuration for the learning workbench."""

        # The browser uses this read-only snapshot to show available routes,
        # tenant allowlists, budget remaining, and policy vocabulary.
        return {
            "policy_version": self.config.policy_version,
            "required_scope": self.config.required_scope,
            "routes": [
                {
                    "route_id": route.route_id,
                    "provider": route.provider,
                    "model": route.model,
                    "quality_tier": route.quality_tier,
                    "timeout_ms": route.timeout_ms,
                    "fallback_route_id": route.fallback_route_id,
                    "input_cost_per_1k": route.input_cost_per_1k,
                    "output_cost_per_1k": route.output_cost_per_1k,
                }
                for route in self.config.routes.values()
            ],
            "tenants": [
                {
                    "tenant_id": tenant_id,
                    "allowed_models": sorted(policy.allowed_models),
                    "allowed_quality_tiers": sorted(policy.allowed_quality_tiers),
                    "remaining_tokens": policy.remaining_tokens,
                    "monthly_token_budget": policy.monthly_token_budget,
                }
                for tenant_id, policy in self.config.tenant_policies.items()
            ],
            "blocked_terms": sorted(self.config.blocked_terms),
            "review_terms": sorted(self.config.review_terms),
        }

    def audit_snapshot(self, limit: int = 50) -> list[dict]:
        """Return recent audit events so the workbench can show decisions."""

        # The UI reverses this list and displays the latest events. Returning
        # dicts keeps the HTTP layer from needing to understand dataclasses.
        return [asdict(event) for event in self.audit_log.events[-limit:]]

    def handle(self, request: GatewayRequest, headers: dict[str, str]) -> GatewayResponse:
        """Execute the complete gateway control path for one model request.

        The important learning point is the order of operations: deterministic
        controls run before the provider call, and every terminal path returns a
        structured response plus an audit event.
        """

        # Sequence support: the trace ID links the response, audit event, and UI
        # decision flow. `started_ms` lets audit include end-to-end latency.
        trace_id = new_trace_id()
        started_ms = now_ms()

        # These defaults make early exits simple. Denied requests should still
        # return a complete response shape even though no model route or usage
        # exists yet.
        route: Route | None = None
        usage = Usage(0, 0)
        output: dict[str, str] = {}

        # Sequence 05-06 / Gate 1: authenticate the caller and bind the request
        # to tenant/app identity. A real gateway would verify JWTs, service
        # credentials, or mTLS identity here; this example uses headers.
        try:
            identity = resolve_identity(headers, request)
        except AuthError as exc:
            # Sequence 09a-11a: auth failures stop before policy/routing and
            # still return a structured denial plus audit record.
            decision = PolicyDecision(False, reason_codes=[exc.reason_code])
            response = self._response(request, "policy_denied", output, decision, None, usage, trace_id)
            self._audit(request, "policy_denied", decision, trace_id, started_ms)
            return response

        # Sequence 07-08 / Gate 2: apply pre-request policy before any provider
        # call. This is where tenant allowlists, scopes, blocked content, PII
        # checks, and human-review triggers are enforced.
        decision = evaluate_pre_request(request, identity, self.config)
        if not decision.allowed:
            # Sequence 09a-11a: policy denials are terminal and audited.
            response = self._response(request, "policy_denied", output, decision, None, usage, trace_id)
            self._audit(request, "policy_denied", decision, trace_id, started_ms)
            return response

        # Review-required requests are not hard failures. They stop before model
        # execution so a human or downstream workflow can approve the request.
        if decision.review_required:
            response = self._response(request, "waiting_review", output, decision, None, usage, trace_id)
            self._audit(request, "review_required", decision, trace_id, started_ms)
            return response

        # Sequence 09b-11b / Gate 3: choose the route and reserve budget before
        # provider execution. Routing and budget failures are policy denials
        # from the caller's perspective because no model is invoked.
        try:
            route = self.route_planner.select_route(request)
            check_budget(self.config, request.tenant_id, estimate_request_tokens(request))
        except (RoutingError, BudgetExceeded) as exc:
            deny = PolicyDecision(False, reason_codes=[exc.reason_code])
            response = self._response(request, "policy_denied", output, deny, route, usage, trace_id)
            self._audit(request, "policy_denied", deny, trace_id, started_ms)
            return response

        # Sequence 12b / Gate 4: optionally serve a cached response. The cache
        # key includes tenant, app, route, model, request content, and policy
        # version so one control context cannot leak into another.
        cache_key = self.cache.key(request, identity, route, self.config.policy_version)
        if request.options.cache_mode in {"read", "read_write"}:
            cached = self.cache.get(cache_key)
            if cached:
                # Sequence 13c-16c: cache hits skip provider execution but still
                # return a full response and audit event.
                #
                # Example:
                #   first request calls provider and stores response
                #   second identical request has same cache key
                #   result -> provider is not called again
                cached_usage = Usage(**cached.usage)
                response = self._response(
                    request,
                    "completed",
                    cached.output,
                    decision,
                    route,
                    cached_usage,
                    trace_id,
                    cached=True,
                )
                self._audit(request, "completed_cache_hit", decision, trace_id, started_ms, cached.output)
                return response

        # Sequence 13d-18d / Gate 5: call the provider only after identity,
        # policy, route, budget, and cache have all been handled. The provider
        # adapter returns text plus token usage for cost and audit.
        try:
            provider_result = self._call_provider(request, route)
            output = {"text": provider_result.text}
            usage = provider_result.usage
            # At this point the provider has returned normalized data:
            #   provider_result.text -> final answer text
            #   provider_result.usage -> input/output token counts
            #
            # The gateway service does not care whether the provider was mock,
            # Amazon Bedrock, Oracle Cloud Infrastructure, or another adapter.

            # Sequence 19d-20d: post-response policy protects the final output,
            # not just the input prompt. In production this may include
            # moderation, DLP, schema validation, or citation checks.
            post_decision = evaluate_post_response(provider_result.text)
            if not post_decision.allowed:
                response = self._response(
                    request, "failed", output, post_decision, route, usage, trace_id
                )
                self._audit(request, "failed", post_decision, trace_id, started_ms, output)
                return response

            # Sequence 21d: budget is consumed after actual usage is known. The
            # earlier check is a preflight estimate; this records real usage.
            consume_budget(self.config, request.tenant_id, usage)

            # Sequence 22d: build the successful response contract.
            response = self._response(request, "completed", output, decision, route, usage, trace_id)
        except ProviderError:
            # Provider failures should be explicit. If degraded execution is not
            # allowed by the caller, the gateway fails closed and audits it.
            if not request.options.allow_degraded:
                failed = PolicyDecision(False, reason_codes=["provider_failure"])
                response = self._response(request, "failed", output, failed, route, usage, trace_id)
                self._audit(request, "failed", failed, trace_id, started_ms)
                return response

            # Sequence 15d-17d: if degraded execution is allowed, the route
            # planner decides which fallback model is acceptable for this route.
            fallback = self.route_planner.fallback_route(route)
            if fallback is None:
                failed = PolicyDecision(False, reason_codes=["fallback_not_available"])
                response = self._response(request, "failed", output, failed, route, usage, trace_id)
                self._audit(request, "failed", failed, trace_id, started_ms)
                return response

            provider_result = self._call_provider(request, fallback)
            route = fallback
            output = {"text": provider_result.text}
            usage = provider_result.usage
            consume_budget(self.config, request.tenant_id, usage)

            # Degraded responses are explicit so callers know the primary route
            # failed and a fallback model served the request.
            #
            # Example:
            #   primary route provider raises ProviderError
            #   allow_degraded = true
            #   fallback route = "fallback"
            #   response.status = "degraded"
            response = self._response(
                request,
                "degraded",
                output,
                decision,
                route,
                usage,
                trace_id,
                degraded_reason="primary_provider_failed",
            )

        # Sequence 23d: only successful primary responses are cached. Degraded,
        # denied, and failed responses are intentionally not cached in this MVP.
        if request.options.cache_mode in {"write", "read_write"} and response.status == "completed":
            self.cache.set(
                cache_key,
                CachedValue(
                    output=response.output,
                    usage={"input_tokens": response.usage.input_tokens, "output_tokens": response.usage.output_tokens},
                    cost=response.cost,
                    route_id=route.route_id if route else "",
                ),
            )

        # Sequence 24d: every terminal path writes an audit event. This is the
        # accountability trail that explains what the gateway decided and why.
        self._audit(request, response.status, response.policy_decision, trace_id, started_ms, output)
        return response

    def _call_provider(self, request: GatewayRequest, route: Route):
        """Sequence 13d/17d: execute the provider adapter for a route."""

        # The service asks for providers by route provider name. Missing
        # providers are treated like provider failures so fallback/failure logic
        # remains centralized in `handle`.
        #
        # Example:
        #   route.provider = "mock-primary"
        #   self.providers["mock-primary"] -> MockProvider instance
        provider = self.providers.get(route.provider)
        if provider is None:
            raise ProviderError(f"provider {route.provider} is not configured")
        return provider.generate(request, route)

    def _response(
        self,
        request: GatewayRequest,
        status: str,
        output: dict[str, str],
        decision: PolicyDecision,
        route: Route | None,
        usage: Usage,
        trace_id: str,
        cached: bool = False,
        degraded_reason: str | None = None,
    ) -> GatewayResponse:
        """Sequence 09a/14c/22d: build the stable response contract.

        Purpose: every terminal path uses one response builder so denied,
        reviewed, cached, completed, degraded, and failed requests have the same
        JSON shape.
        """

        # This object is what the HTTP layer serializes to JSON. Keeping the
        # shape stable means callers can handle all statuses the same way:
        #   status
        #   output
        #   policy_decision
        #   route
        #   usage
        #   observability
        return GatewayResponse(
            request_id=request.request_id,
            status=status,
            output=output,
            policy_decision=decision,
            route=route,
            usage=usage,
            cost={"estimated_usd": estimate_cost(route, usage)},
            observability={
                "trace_id": trace_id,
                "policy_version": self.config.policy_version,
                "model_route": route.route_id if route else None,
                "decision_flow": self._decision_flow(
                    status=status,
                    decision=decision,
                    route=route,
                    cached=cached,
                    degraded_reason=degraded_reason,
                ),
            },
            cached=cached,
            degraded_reason=degraded_reason,
        )

    def _decision_flow(
        self,
        status: str,
        decision: PolicyDecision,
        route: Route | None,
        cached: bool,
        degraded_reason: str | None,
    ) -> list[dict[str, str]]:
        """Create a compact UI-friendly explanation of the request path.

        This is not business logic; it translates the final status and reason
        codes into the step list shown by the learning workbench.
        """

        # Reason-code groups map low-level failures to the high-level flow steps
        # displayed in the browser: Auth, Policy, Budget, Route, Cache, Provider.
        #
        # Example:
        #   reason_codes = {"budget_exhausted"}
        #   Auth -> passed
        #   Policy -> passed
        #   Budget -> failed
        #   Provider -> skipped
        reason_codes = set(decision.reason_codes)
        auth_failures = {
            "missing_bearer_token",
            "missing_tenant_header",
            "tenant_mismatch",
            "missing_app_header",
        }
        budget_failures = {"budget_exhausted", "unknown_tenant"}
        routing_failures = {"route_not_found", "requested_model_has_no_route"}

        # Auth fails only for identity/header problems. Later failures leave
        # auth as passed because the caller identity was valid.
        auth_status = "failed" if reason_codes & auth_failures else "passed"

        # Policy can pass, fail, or require review. Budget and routing denials
        # are shown in their own steps rather than blamed on policy.
        if status == "waiting_review" or decision.review_required:
            policy_status = "review"
        elif status == "policy_denied" and not (reason_codes & (budget_failures | routing_failures | auth_failures)):
            policy_status = "failed"
        else:
            policy_status = "passed" if auth_status == "passed" else "skipped"

        # Budget only runs after auth and policy pass.
        if reason_codes & budget_failures:
            budget_status = "failed"
        elif auth_status == "passed" and policy_status == "passed":
            budget_status = "passed"
        else:
            budget_status = "skipped"

        # Route can fail independently when the requested tier/model has no route.
        if reason_codes & routing_failures:
            route_status = "failed"
        elif route is not None:
            route_status = "passed"
        elif budget_status == "passed":
            route_status = "skipped"
        else:
            route_status = "skipped"

        # Cache is hit, miss, or skipped depending on whether a route existed and
        # whether the response came from the cache.
        if cached:
            cache_status = "hit"
        elif route is not None and status in {"completed", "degraded", "failed"}:
            cache_status = "miss"
        else:
            cache_status = "skipped"

        # Provider status explains whether model execution happened, failed, or
        # used fallback.
        if cached:
            provider_status = "skipped"
        elif degraded_reason:
            provider_status = "fallback"
        elif "provider_failure" in reason_codes or "fallback_not_available" in reason_codes:
            provider_status = "failed"
        elif route is not None and status in {"completed", "degraded"}:
            provider_status = "passed"
        else:
            provider_status = "skipped"

        return [
            {"name": "Auth", "status": auth_status, "detail": "identity, tenant, app, and scope"},
            {"name": "Policy", "status": policy_status, "detail": ", ".join(decision.reason_codes) or "allowed"},
            {"name": "Budget", "status": budget_status, "detail": "token budget check"},
            {"name": "Route", "status": route_status, "detail": route.route_id if route else "no route selected"},
            {"name": "Cache", "status": cache_status, "detail": "tenant and policy scoped"},
            {"name": "Provider", "status": provider_status, "detail": degraded_reason or (route.provider if route else "not called")},
            {"name": "Audit", "status": "written", "detail": "decision event persisted"},
        ]

    def _audit(
        self,
        request: GatewayRequest,
        action: str,
        decision: PolicyDecision,
        trace_id: str,
        started_ms: int,
        output: dict[str, str] | None = None,
    ) -> None:
        """Sequence 10a/15c/24d: write one terminal gateway decision.

        The audit event stores hashes instead of raw prompt/response content to
        demonstrate an important production pattern: preserve traceability while
        reducing sensitive-data exposure in operational logs.
        """

        # The audit record is intentionally compact but complete enough to answer:
        # who/tenant, what action, what decision, which trace, input/output hash,
        # and how long the request took.
        self.audit_log.write(
            AuditEvent(
                request_id=request.request_id,
                tenant_id=request.tenant_id,
                action=action,
                decision={
                    "allowed": decision.allowed,
                    "review_required": decision.review_required,
                    "reason_codes": decision.reason_codes,
                    "risk_tier": decision.risk_tier,
                },
                trace_id=trace_id,
                input_hash=hash_payload(
                    {
                        "task": request.input.task,
                        "content": request.input.content,
                        "options": request.options,
                    }
                ),
                output_hash=hash_payload(output or {}),
                latency_ms=now_ms() - started_ms,
            )
        )


def create_default_service() -> GatewayService:
    """Wire the example with default config and deterministic mock providers."""

    config = default_config()

    # The primary mock provider can be configured to fail when the prompt
    # contains this marker. That powers the fallback scenario in the workbench.
    providers: dict[str, ModelProvider] = {
        "mock-primary": MockProvider("mock-primary", fail_on=("simulate-provider-failure",)),
        "mock-fallback": MockProvider("mock-fallback"),
    }
    return GatewayService(config=config, providers=providers)
