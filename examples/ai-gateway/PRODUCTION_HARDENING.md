# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP is intentionally small. A production AI gateway needs stronger implementation choices across identity, storage, provider integration, resilience, observability, and compliance.

Reference code sketch: [production_reference.py](production_reference.py)

The examples below are reference sketches for learning. They are intentionally not wired into the MVP runtime.

## Identity and Authorization

- Replace demo bearer-token checks with enterprise identity provider integration.
- Validate JWT issuer, audience, expiration, subject, scopes, tenant, and app claims.
- Enforce tenant and app authorization before cache lookup or provider invocation.
- Keep provider credentials out of product applications.

Best production option: use an enterprise OIDC/OAuth2 identity provider, validate JWTs at the gateway, and derive tenant/app authorization from signed claims or a tenant authorization service. Product applications should call the gateway with user/app identity; only the gateway should hold provider credentials.

```python
# Reference shape: OIDC JWT validation at the gateway boundary.
#
# Libraries commonly used in production:
# - PyJWT or Authlib for JWT validation
# - IdP JWKS endpoint for public signing keys
# - internal tenant/app authorization service for entitlement checks
#
# from jwt import PyJWKClient, decode as jwt_decode
#
# class OidcJwtVerifier:
#     def __init__(self, issuer: str, audience: str, jwks_url: str):
#         self.issuer = issuer
#         self.audience = audience
#         self.jwks_client = PyJWKClient(jwks_url)
#
#     def verify(self, authorization_header: str) -> VerifiedJwtClaims:
#         # 1. Require "Bearer <token>".
#         token = authorization_header.removeprefix("Bearer ").strip()
#
#         # 2. Fetch the signing key from the IdP JWKS endpoint.
#         signing_key = self.jwks_client.get_signing_key_from_jwt(token).key
#
#         # 3. Validate signature, issuer, audience, and expiration.
#         claims = jwt_decode(
#             token,
#             key=signing_key,
#             algorithms=["RS256"],
#             issuer=self.issuer,
#             audience=self.audience,
#             options={"require": ["exp", "iss", "aud", "sub"]},
#         )
#
#         # 4. Extract tenant/app/scopes from trusted signed claims.
#         return VerifiedJwtClaims(
#             subject=claims["sub"],
#             tenant_id=claims["tenant_id"],
#             app_id=claims["app_id"],
#             scopes=set(claims.get("scp", [])),
#             issuer=claims["iss"],
#             audience=claims["aud"],
#         )
#
#
# def authorize_gateway_access(claims: VerifiedJwtClaims) -> None:
#     # Check app belongs to tenant before any cache lookup or provider call.
#     # This prevents a caller from using a valid JWT for the wrong tenant/app.
#     if "organization-ai-gateway:execute" not in claims.scopes:
#         raise PermissionError("missing_gateway_execute_scope")
#
#     # Example service call:
#     # tenant_authz.require_app_enabled(claims.tenant_id, claims.app_id)
```

## Policy

- Move policy rules into a versioned policy engine or signed policy bundle.
- Separate pre-request policy, route policy, post-response policy, and retention policy.
- Add data classification controls for public, internal, confidential, regulated, and secret data.
- Add policy reason codes that are stable enough for audit and analytics.

Best production option: keep policy outside code as a signed, versioned bundle. Evaluate policies through a policy decision point such as OPA, Cedar, or an internal policy service. Include the policy version in audit events, cache keys, and response metadata.

```python
# Reference shape: signed versioned policy bundle.
#
# class SignedPolicyBundleStore:
#     def load_active_bundle(self) -> VersionedPolicyBundle:
#         # 1. Load bundle from controlled config storage.
#         # 2. Verify signature and approval metadata.
#         # 3. Return immutable policy version.
#         ...
#
#
# class GatewayPolicyEngine:
#     def __init__(self, bundle_store, policy_client):
#         self.bundle_store = bundle_store
#         self.policy_client = policy_client
#
#     def evaluate_pre_request(self, claims, request) -> dict:
#         bundle = self.bundle_store.load_active_bundle()
#
#         # Input to OPA/Cedar/internal policy service.
#         policy_input = {
#             "tenant_id": claims.tenant_id,
#             "app_id": claims.app_id,
#             "user_id": claims.subject,
#             "scopes": sorted(claims.scopes),
#             "requested_model": request.get("options", {}).get("requested_model"),
#             "task": request.get("input", {}).get("task"),
#             "data_classification": classify_request_data(request),
#         }
#
#         # Example policy service call:
#         # decision = self.policy_client.evaluate("gateway.pre_request", policy_input)
#         decision = {
#             "allowed": True,
#             "review_required": False,
#             "reason_codes": [],
#             "policy_version": bundle.version,
#             "cache_allowed": policy_input["data_classification"] in {"public", "internal"},
#         }
#         return decision
#
#     def evaluate_route(self, claims, route) -> dict:
#         # Route policy decides whether this tenant/app can use this provider,
#         # model, region, and quality tier.
#         return {
#             "allowed": True,
#             "reason_codes": [],
#             "policy_version": self.bundle_store.load_active_bundle().version,
#         }
#
#     def evaluate_post_response(self, response) -> dict:
#         # Post-response policy can redact unsafe output, block retention,
#         # or route the response to human review.
#         return {
#             "allowed": True,
#             "redactions": [],
#             "retention": "metadata_only",
#         }
```

## Routing

- Store routes in a controlled config store with review and rollback.
- Include provider health, model quality, latency, cost, and region in route selection.
- Support canary routes and percentage-based rollout.
- Require approval for route changes that affect regulated workflows.

Best production option: use a reviewed route configuration store and a deterministic route selector that scores candidate routes using health, quality, latency, cost, region, and rollout percentage.

```python
# Reference shape: production route selection.
#
# def choose_route(routes: list[RouteCandidate], request_hash: str) -> RouteCandidate:
#     # 1. Remove unhealthy routes.
#     candidates = [route for route in routes if route.health_score >= 0.95]
#
#     # 2. Apply canary rollout deterministically.
#     # The same request hash maps consistently into the same rollout bucket.
#     bucket = int(request_hash[:8], 16) % 100
#     candidates = [
#         route for route in candidates
#         if route.rollout_percentage == 100 or bucket < route.rollout_percentage
#     ]
#
#     # 3. Score route quality, health, latency, and cost.
#     def route_score(route: RouteCandidate) -> float:
#         return (
#             route.quality_score * 0.45
#             + route.health_score * 0.30
#             - min(route.p95_latency_ms / 10_000, 1.0) * 0.15
#             - min(route.estimated_cost_per_1k_tokens / 0.10, 1.0) * 0.10
#         )
#
#     # 4. Highest score wins. The selected route is still checked by route policy.
#     return max(candidates, key=route_score)
#
#
# def approve_route_config_change(change_request):
#     # For regulated workflows, require human approval and rollback metadata.
#     # route_config_store.publish(
#     #     version="routes-2026-06-21",
#     #     routes=reviewed_routes,
#     #     approved_by="platform-review-board",
#     #     rollback_version="routes-2026-06-14",
#     # )
#     ...
```

## Budget and Cost

- Replace in-memory token counters with an atomic ledger.
- Track estimated and actual tokens separately.
- Support daily and monthly quotas by tenant, app, workflow, user, route, provider, and model.
- Alert on abnormal token growth or provider cost spikes.

Best production option: reserve estimated usage before provider invocation in a transactional ledger, then commit actual tokens and cost after the provider returns. This prevents race conditions across many gateway instances.

```python
# Reference shape: atomic token reservation.
#
# def reserve_estimated_tokens(db, tenant_id: str, app_id: str, estimated_tokens: int) -> str:
#     with db.transaction() as tx:
#         # SELECT quota row FOR UPDATE so concurrent gateway instances cannot
#         # overspend the same remaining budget.
#         quota = tx.fetch_one(
#             "SELECT remaining_tokens FROM tenant_quota WHERE tenant_id = ? FOR UPDATE",
#             [tenant_id],
#         )
#
#         if quota.remaining_tokens < estimated_tokens:
#             raise PermissionError("budget_exhausted")
#
#         reservation_id = new_id("reservation")
#         tx.execute(
#             "INSERT INTO token_reservation(id, tenant_id, app_id, estimated_tokens, status) VALUES (?, ?, ?, ?, 'reserved')",
#             [reservation_id, tenant_id, app_id, estimated_tokens],
#         )
#         tx.execute(
#             "UPDATE tenant_quota SET remaining_tokens = remaining_tokens - ? WHERE tenant_id = ?",
#             [estimated_tokens, tenant_id],
#         )
#         return reservation_id
#
#
# def commit_actual_usage(db, reservation_id: str, input_tokens: int, output_tokens: int, cost_usd: float) -> None:
#     with db.transaction() as tx:
#         # Actual usage may be lower or higher than estimate. Track both.
#         tx.execute(
#             "UPDATE token_reservation SET input_tokens=?, output_tokens=?, cost_usd=?, status='committed' WHERE id=?",
#             [input_tokens, output_tokens, cost_usd, reservation_id],
#         )
#         tx.execute(
#             "INSERT INTO token_usage_daily(reservation_id, input_tokens, output_tokens, cost_usd) VALUES (?, ?, ?, ?)",
#             [reservation_id, input_tokens, output_tokens, cost_usd],
#         )
```

## Provider Integration

- Add real provider adapters with timeout, retry, cancellation, and error normalization.
- Enforce request and response size limits.
- Add provider-specific schema translation behind a stable internal contract.
- Add circuit breakers for repeated timeouts or elevated error rates.

Best production option: keep every provider behind a stable internal `generate()` contract. Put provider SDK shape, timeout, retry, size limits, and circuit breaker handling inside the adapter.

```python
# Reference shape: provider adapter with timeout, retry, and circuit breaker.
#
# class ProductionProviderAdapter:
#     def __init__(self, provider_client, circuit_breaker, timeout_ms: int):
#         self.provider_client = provider_client
#         self.circuit_breaker = circuit_breaker
#         self.timeout_ms = timeout_ms
#
#     def generate(self, route: RouteCandidate, gateway_request: dict) -> dict:
#         if not self.circuit_breaker.allow_request(route.route_id):
#             raise RuntimeError("provider_route_circuit_open")
#
#         request_payload = translate_gateway_request_to_provider_schema(gateway_request, route)
#         enforce_size_limit(request_payload, max_bytes=256_000)
#
#         for attempt in range(3):
#             try:
#                 # Example call could be AWS Bedrock Converse, OCI chat,
#                 # OpenAI Responses API, or another provider SDK.
#                 provider_response = self.provider_client.generate(
#                     payload=request_payload,
#                     timeout_ms=self.timeout_ms,
#                 )
#                 enforce_size_limit(provider_response, max_bytes=1_000_000)
#                 self.circuit_breaker.record_success(route.route_id)
#                 return normalize_provider_response(provider_response)
#             except TimeoutError:
#                 self.circuit_breaker.record_failure(route.route_id, "timeout")
#                 if attempt == 2:
#                     raise RuntimeError("provider_timeout")
#             except Exception as exc:
#                 self.circuit_breaker.record_failure(route.route_id, type(exc).__name__)
#                 raise RuntimeError("provider_failure") from exc
```

## Caching

- Use a production cache with TTL, encryption, metrics, and tenant isolation.
- Include tenant, app, route, model, policy version, schema version, data classification, and prompt hash in cache keys.
- Avoid caching sensitive or regulated payloads unless policy explicitly allows it.

Best production option: use Redis/Valkey or another managed cache with encryption, TTL, tenant-scoped keys, and policy-based cache eligibility. Cache only after policy says the request and response are cacheable.

```python
# Reference shape: scoped encrypted cache key.
#
# import hashlib
# import json
#
# def canonical_hash(value: dict) -> str:
#     # Canonical JSON prevents equivalent payloads from producing different keys.
#     serialized = json.dumps(value, sort_keys=True, separators=(",", ":"))
#     return hashlib.sha256(serialized.encode("utf-8")).hexdigest()
#
#
# def build_cache_key(claims, route, request, policy_version: str, schema_version: str) -> str:
#     prompt_hash = canonical_hash({
#         "task": request["input"]["task"],
#         "content": request["input"].get("content", ""),
#         "options": request.get("options", {}),
#     })
#     return ":".join([
#         "ai-gateway",
#         claims.tenant_id,
#         claims.app_id,
#         route.route_id,
#         route.model,
#         policy_version,
#         schema_version,
#         request["data_classification"],
#         prompt_hash,
#     ])
#
#
# def maybe_cache_response(cache, key: str, response: dict, policy_decision: dict) -> None:
#     if not policy_decision["cache_allowed"]:
#         return
#     encrypted = encrypt_for_cache(response)
#     cache.setex(key, ttl_seconds=300, value=encrypted)
```

## Audit and Retention

- Write audit events to durable append-only storage.
- Store hashes and metadata by default; store raw payloads only when policy allows it.
- Define retention periods for traces, audit records, cache entries, and evaluation samples.
- Add deletion and redaction workflows.

Best production option: write immutable audit events to append-only storage such as Kafka plus object-lock storage, an append-only database table, or a ledger service. Store hashes and metadata by default.

```python
# Reference shape: append-only audit event with hash chaining.
#
# def write_audit_event(audit_store, previous_event_hash: str | None, event: dict) -> str:
#     minimized_event = {
#         "event_id": new_id("audit"),
#         "timestamp": now_iso8601(),
#         "tenant_id": event["tenant_id"],
#         "app_id": event["app_id"],
#         "user_id": event["user_id"],
#         "action": event["action"],
#         "route_id": event.get("route_id"),
#         "model": event.get("model"),
#         "policy_version": event["policy_version"],
#         "reason_codes": event.get("reason_codes", []),
#         "request_hash": canonical_hash(event.get("request_metadata", {})),
#         "response_hash": canonical_hash(event.get("response_metadata", {})),
#         "previous_event_hash": previous_event_hash,
#     }
#     minimized_event["event_hash"] = canonical_hash(minimized_event)
#
#     # Append only. Do not update or delete audit events directly.
#     audit_store.append(minimized_event)
#     return minimized_event["event_hash"]
#
#
# def redact_payload_by_policy(payload_store, payload_id: str, reason: str) -> None:
#     # Deletion/redaction workflow should preserve audit metadata while removing
#     # raw payload content when retention or privacy policy requires it.
#     payload_store.replace_payload_with_redaction_marker(payload_id, reason)
```

## Observability

- Add distributed tracing with request, route, provider, model, policy version, and tenant attributes.
- Emit metrics for routing latency, provider latency, fallback rate, cache hit rate, policy denial rate, token usage, and cost.
- Add structured logs with sensitive fields redacted.
- Page on user-impacting failures, provider outages, audit write failures, and error-budget burn.

Best production option: use OpenTelemetry traces and metrics, structured redacted logs, and SLO-based alerts. Never log raw prompts or outputs by default.

```python
# Reference shape: OpenTelemetry-style instrumentation.
#
# def handle_with_telemetry(tracer, meter, logger, claims, route, policy_version, handler):
#     with tracer.start_as_current_span("ai_gateway.handle") as span:
#         span.set_attribute("tenant_id", claims.tenant_id)
#         span.set_attribute("app_id", claims.app_id)
#         span.set_attribute("route_id", route.route_id)
#         span.set_attribute("provider", route.provider)
#         span.set_attribute("model", route.model)
#         span.set_attribute("policy_version", policy_version)
#
#         try:
#             result = handler()
#             meter.counter("gateway.requests.completed").add(1, {"route_id": route.route_id})
#             meter.histogram("gateway.provider.latency_ms").record(result.provider_latency_ms)
#             meter.counter("gateway.tokens.input").add(result.input_tokens)
#             meter.counter("gateway.tokens.output").add(result.output_tokens)
#             return result
#         except Exception as exc:
#             meter.counter("gateway.requests.failed").add(1, {"error_type": type(exc).__name__})
#             logger.error(
#                 "gateway_request_failed",
#                 extra=redact({
#                     "tenant_id": claims.tenant_id,
#                     "app_id": claims.app_id,
#                     "route_id": route.route_id,
#                     "error_type": type(exc).__name__,
#                 }),
#             )
#             raise
```

## Evaluation

- Add golden test cases for policy, routing, fallback, cache, and provider response validation.
- Replay sampled production traces against new route and policy versions.
- Add regression gates for policy violations, latency, fallback behavior, and cost accounting.
- Keep LLM-judge evaluation separate from the gateway service under test.

Best production option: run offline evaluation in CI before route, model, prompt, or policy changes. Compare candidate behavior against a baseline and block releases on regressions.

```python
# Reference shape: gateway release gate.
#
# def evaluate_gateway_candidate(candidate_config, baseline_config, golden_cases, sampled_traces):
#     candidate_report = run_gateway_eval(
#         config=candidate_config,
#         cases=[*golden_cases, *sampled_traces],
#     )
#     baseline_report = run_gateway_eval(
#         config=baseline_config,
#         cases=[*golden_cases, *sampled_traces],
#     )
#
#     regressions = compare_reports(candidate_report, baseline_report)
#     if regressions["policy_violations"] > 0:
#         return {"passed": False, "reason_codes": ["policy_regression"]}
#     if regressions["p95_latency_ms"] > 250:
#         return {"passed": False, "reason_codes": ["latency_regression"]}
#     if regressions["fallback_rate_delta"] > 0.05:
#         return {"passed": False, "reason_codes": ["fallback_regression"]}
#     if regressions["cost_delta_percent"] > 10:
#         return {"passed": False, "reason_codes": ["cost_regression"]}
#
#     return {"passed": True, "reason_codes": []}
```

## Deployment

- Run multiple gateway instances across availability zones.
- Use readiness checks that include route config and provider health dependencies.
- Keep provider failure isolated by circuit breaker and route.
- Use zero-downtime config rollout with rollback.

Best production option: deploy stateless gateway instances across zones, keep runtime state in managed stores, and roll out route/policy config independently with canary and rollback.

```python
# Reference shape: readiness and zero-downtime config rollout.
#
# def readiness_check(route_store, policy_store, provider_health) -> dict:
#     checks = {
#         "route_config_loaded": route_store.active_version() is not None,
#         "policy_bundle_loaded": policy_store.active_version() is not None,
#         "primary_provider_healthy": provider_health.is_healthy("primary"),
#         "fallback_provider_healthy": provider_health.is_healthy("fallback"),
#     }
#     return {
#         "ready": all(checks.values()),
#         "checks": checks,
#     }
#
#
# def rollout_new_route_config(route_store, new_version: str):
#     # 1. Publish config as inactive.
#     route_store.publish(version=new_version, active=False)
#
#     # 2. Enable canary routes for 1 percent of traffic.
#     route_store.set_rollout(version=new_version, percentage=1)
#
#     # 3. Watch SLOs: error rate, latency, fallback rate, policy denials, cost.
#     if slo_monitor.has_regression(version=new_version):
#         route_store.rollback()
#         return
#
#     # 4. Gradually increase traffic.
#     for percentage in [5, 25, 50, 100]:
#         route_store.set_rollout(version=new_version, percentage=percentage)
#         if slo_monitor.has_regression(version=new_version):
#             route_store.rollback()
#             return
```
