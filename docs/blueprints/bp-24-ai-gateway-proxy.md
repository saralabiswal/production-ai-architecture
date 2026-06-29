# BP-24 Design an AI Gateway/Proxy for Managing LLM Access

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | BP-24 |
| Area | AI System Design |
| Difficulty | Hard |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

An AI gateway is the shared control plane between internal product teams and external or internal model providers. It standardizes provider access, model routing, policy checks, rate limits, cost attribution, fallback behavior, observability, and audit.

The gateway should not be a thin pass-through. In an organization with several product lines, direct model access creates inconsistent security controls, hidden cost growth, weak incident response, and no common operating model. A production gateway gives teams one stable API while platform owners retain deterministic control over policy, budgets, model availability, and provider risk.

The working assumption for this blueprint is:

- 4 product lines
- 100 million tokens per day
- P95 gateway routing overhead under 30 ms, excluding model latency
- 99.95 percent availability target for the shared gateway entry point

## Problem Definition

The organization needs many applications to use LLMs, but each application should not independently solve provider credentials, prompt policy, model routing, cost tracking, PII handling, retries, fallback, audit logging, and observability.

A naive design forwards application prompts directly to a model provider. That fails in production because it has:

- no consistent authorization boundary
- no tenant or product budget enforcement
- no provider abstraction
- no common retry and fallback policy
- no policy gate before sensitive data leaves the organization
- no audit trail for who sent what, to which model, and why
- no unified token and cost ledger
- no way to block unsafe model usage or route high-risk requests differently

The gateway must keep application integration simple while enforcing platform controls consistently.

## Core Requirements

### Functional Requirements

- Accept authenticated requests from internal applications and product teams.
- Carry `tenant_id`, `user_id`, `app_id`, request ID, idempotency key, route, and policy version through the full flow.
- Authorize callers before any provider invocation.
- Enforce allowed models, scopes, data classification rules, and product-specific policy.
- Select a model route based on quality tier, risk tier, latency budget, cost budget, provider health, and model allowlists.
- Translate a stable internal request contract into provider-specific request formats.
- Support provider fallback and degraded responses when the primary model route is unavailable.
- Track estimated and actual token usage.
- Attribute cost by tenant, application, workflow, route, provider, and model.
- Cache eligible prompts or responses when policy allows it.
- Return structured output with policy status, route details, usage, cost estimate, and trace ID.
- Persist audit events with input/output hashes, policy decisions, provider route, latency, and status.

### Non-Functional Requirements

- P95 gateway overhead should stay under 30 ms for normal routing and policy checks.
- Provider calls should have explicit timeout budgets; the source blueprint uses 12 seconds for model calls and 30 seconds end to end.
- The shared gateway entry point should target 99.95 percent availability.
- Every side-effecting operation should be idempotent or safely retryable.
- Tenant, user, application, and source-system boundaries must be enforced before model invocation.
- Observability must include traces, metrics, structured logs, audit records, quality signals, and cost attribution.
- Degraded behavior must be intentional: cached result, smaller model, fallback provider, async queue, or human review.

## Logical Architecture

[Logical architecture diagram](../diagrams/ai-gateway/logical.md)

```text
Internal application
  -> AI Gateway API
  -> Identity and tenant boundary
  -> Policy and data classification
  -> Budget, quota, and rate checks
  -> Route planner
  -> Cache lookup
  -> Provider adapter
  -> Output validation
  -> Audit, metrics, and cost ledger
  -> Structured gateway response
```

Conceptually, the model provider is behind a deterministic control boundary. Product teams ask for an AI capability; the gateway decides whether the request is allowed, which model route is appropriate, how much budget it can use, what needs to be logged, and what degraded behavior is acceptable.

The gateway can optionally use a model for prompt classification, but it should not depend on AI for core authorization, pricing, state transitions, policy enforcement, provider health, or audit.

## Technical Architecture

[Physical architecture diagram](../diagrams/ai-gateway/physical.md)

```text
Clients
  Product apps, internal tools, batch jobs

Edge
  API gateway, authentication, request size limits, idempotency key validation

Gateway Core
  Request normalizer
  Policy engine
  Budget and quota service
  Route planner
  Cache manager
  Provider adapter layer
  Response validator

Provider Layer
  OpenAI adapter
  Internal model adapter
  Fallback provider adapter
  Mock/test adapter

Data Stores
  Policy store
  Route config store
  Cost ledger
  Audit log
  Cache
  Provider health state

Operations
  Metrics
  Traces
  Structured logs
  Alerts
  Evaluation replay
  Cost reports
```

The route planner is the core gateway decision point. It receives an authenticated request plus policy and budget context, then chooses a route such as:

- low-latency route for autocomplete and simple classification
- standard route for general application requests
- high-quality route for complex reasoning
- restricted route for sensitive data
- fallback route when the primary provider is unhealthy
- review route for high-risk or policy-defined workflows

## Runtime Flow

[Runtime sequence diagram](../diagrams/ai-gateway/runtime-sequence.md)

1. Client sends a request with identity, tenant, app ID, idempotency key, task payload, quality tier, and latency budget.
2. Gateway authenticates the caller and validates tenant/app authorization.
3. Gateway creates a root trace and normalizes the request into the internal contract.
4. Policy engine checks scopes, model allowlists, data classification, and blocked content rules.
5. Budget service checks tenant/application token budget and cost limits.
6. Route planner selects provider, model, timeout, retry behavior, fallback route, and cache policy.
7. Cache manager returns a policy-eligible cached response when available.
8. Provider adapter translates the request and calls the selected model provider.
9. Circuit breaker opens or fallback route is used when provider health is poor or a call fails within retry limits.
10. Response validator checks schema, refusal state, provider metadata, and policy conditions.
11. Cost ledger records estimated and actual usage.
12. Audit, metrics, traces, and structured logs are written.
13. Gateway returns a structured response with result, status, policy decision, route, usage, cost, and trace ID.

## Offline Pipeline

The offline side of the gateway keeps the online path fast and governable.

- Provider benchmarking measures latency, quality, error rate, and cost by route.
- Policy distribution publishes signed policy snapshots to gateway instances.
- Prompt and schema registry publishes versioned templates and output contracts.
- Cost reporting aggregates token usage by tenant, app, model, provider, and workflow.
- Evaluation replay samples production traces and compares route decisions against golden scenarios.
- Provider health jobs update route eligibility and circuit breaker thresholds.
- Retention jobs redact or delete payloads according to policy.

## Data Model

```sql
CREATE TABLE ai_gateway_request (
  request_id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  app_id TEXT NOT NULL,
  user_id TEXT NOT NULL,
  idempotency_key TEXT UNIQUE NOT NULL,
  quality_tier TEXT NOT NULL,
  risk_tier TEXT NOT NULL,
  status TEXT NOT NULL,
  route_id TEXT,
  policy_version TEXT NOT NULL,
  prompt_hash TEXT NOT NULL,
  response_hash TEXT,
  created_at TIMESTAMPTZ NOT NULL,
  completed_at TIMESTAMPTZ
);

CREATE TABLE model_route (
  route_id TEXT PRIMARY KEY,
  provider TEXT NOT NULL,
  model TEXT NOT NULL,
  quality_tier TEXT NOT NULL,
  max_input_tokens INTEGER NOT NULL,
  timeout_ms INTEGER NOT NULL,
  fallback_route_id TEXT,
  enabled BOOLEAN NOT NULL,
  policy_version TEXT NOT NULL
);

CREATE TABLE cost_ledger_entry (
  entry_id UUID PRIMARY KEY,
  request_id TEXT NOT NULL REFERENCES ai_gateway_request(request_id),
  tenant_id TEXT NOT NULL,
  app_id TEXT NOT NULL,
  provider TEXT NOT NULL,
  model TEXT NOT NULL,
  input_tokens INTEGER NOT NULL,
  output_tokens INTEGER NOT NULL,
  estimated_cost_usd NUMERIC(12,6) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE audit_event (
  event_id UUID PRIMARY KEY,
  request_id TEXT NOT NULL,
  tenant_id TEXT NOT NULL,
  actor_type TEXT NOT NULL,
  action TEXT NOT NULL,
  input_hash TEXT,
  output_hash TEXT,
  decision JSONB NOT NULL,
  latency_ms INTEGER,
  created_at TIMESTAMPTZ NOT NULL
);
```

## API, Tool, and Event Contracts

```http
POST /v1/llm-gateway/responses
Authorization: Bearer <token>
X-Tenant-Id: <tenant_id>
X-App-Id: <app_id>
Idempotency-Key: <tenant_id>:<request_hash>:<workflow_version>
```

Request:

```json
{
  "tenant_id": "tnt_123",
  "user_id": "usr_456",
  "request_id": "req_2026_001",
  "input": {
    "task": "summarize the support conversation",
    "content": "conversation text",
    "constraints": {
      "latency_budget_ms": 3000,
      "max_output_tokens": 500
    }
  },
  "options": {
    "quality_tier": "standard",
    "requested_model": null,
    "allow_degraded": true,
    "cache_mode": "read_write"
  }
}
```

Response:

```json
{
  "request_id": "req_2026_001",
  "status": "completed",
  "output": {
    "text": "summary text"
  },
  "policy_decision": {
    "allowed": true,
    "review_required": false,
    "reason_codes": []
  },
  "route": {
    "route_id": "standard",
    "provider": "provider_a",
    "model": "model-standard"
  },
  "usage": {
    "input_tokens": 1200,
    "output_tokens": 220
  },
  "cost": {
    "estimated_usd": 0.0042
  },
  "observability": {
    "trace_id": "trace_123",
    "policy_version": "policy_2026_01"
  }
}
```

Events:

- `ai.gateway.requested`
- `ai.gateway.completed`
- `ai.gateway.degraded`
- `ai.gateway.failed`
- `ai.gateway.policy_denied`
- `ai.gateway.fallback_used`

Idempotency rule:

The same idempotency key returns the original terminal result or current run status without duplicating provider calls, cost records, or downstream side effects.

## Failure Handling

- Transient provider failures use bounded retry with exponential backoff and jitter.
- Retry attempts never exceed request timeout or token/cost budget.
- Provider circuit breakers prevent repeated calls to unhealthy providers.
- Structural failures, such as schema violations or missing permissions, do not retry.
- If primary provider fails and `allow_degraded=true`, route to fallback model or cached response.
- If output validation fails, attempt one repair route only when the workflow permits it.
- If policy denies the request, return a typed denial with reason codes and trace ID.
- If cost ledger or audit write fails, the gateway should fail closed for high-risk workflows and queue recovery for low-risk workflows.
- Dead-letter queues retain failed async jobs with input hash, failure class, retry count, and recovery owner.

## Security, Privacy, and Policy

- Identity is propagated with tenant ID, app ID, user ID, role, scopes, and data classification labels.
- Tenant authorization is enforced before cache lookup or provider invocation.
- Model allowlists prevent applications from using unapproved providers or models.
- PII detection and redaction happen before logs, traces, evaluation samples, or provider calls where required.
- Prompt injection checks are applied to retrieved or user-supplied content before tool-capable routes.
- Sensitive payload retention is controlled by policy; logs should store hashes and metadata by default.
- Side-effecting workflows require idempotency keys, policy approval, and audit events.
- Human review is required for high-impact, regulated, low-confidence, or policy-defined sensitive workflows.

## Observability

Root span attributes:

- `tenant.id`
- `app.id`
- `ai.gateway.request_id`
- `ai.gateway.route_id`
- `ai.provider`
- `ai.model`
- `ai.policy_version`
- `ai.quality_tier`
- `ai.risk_tier`
- `ai.status`

Core metrics:

- `gateway.request.count`
- `gateway.routing.latency_ms`
- `gateway.provider.latency_ms`
- `gateway.provider.error_rate`
- `gateway.fallback.rate`
- `gateway.cache.hit_rate`
- `gateway.policy.denied_rate`
- `gateway.tokens.by_tenant`
- `gateway.cost.by_tenant`
- `gateway.audit.write_success_rate`

SLOs:

- 99.95 percent gateway entry-point availability
- P95 gateway overhead under 30 ms
- audit write success above 99.99 percent
- provider fallback success above agreed threshold
- cost ledger completeness above 99.9 percent

Alerts should page only when user impact, provider outage, audit failure, or error-budget burn is high. Low-severity quality drift should route to backlog review or evaluation triage.

## Evaluation

Evaluation should cover route decisions, policy decisions, and provider behavior.

- Contract tests validate request schema, response schema, headers, error codes, and policy reason codes.
- Golden traces cover allowed requests, denied models, missing scopes, budget exhaustion, PII handling, provider fallback, cache hits, and malformed provider responses.
- Load tests measure routing overhead separately from provider latency.
- Replay tests compare new routing policy against sampled production traffic.
- Cost regression tests verify token and cost accounting by tenant and route.
- Safety tests verify high-risk tasks route to review or restricted models.

Regression gates should block rollout when:

- policy violations exceed threshold
- routing latency exceeds budget
- cost ledger completeness drops
- fallback behavior regresses
- denied requests become allowed without an approved policy change

## Cost and Latency Trade-Offs

- Large models improve quality but increase cost and tail latency; route them only for workflows that need them.
- Smaller models are suitable for classification, extraction, drafts, and low-risk paths.
- Response caching reduces cost but requires strict cache-key design using tenant, prompt hash, route, model, policy version, and data classification.
- Prompt caching helps repeated system prompts and tool schemas but should not hide policy changes.
- Synchronous execution gives faster product feedback but has strict timeout limits.
- Async execution is better for large batch jobs, low-priority enrichment, and expensive evaluation.
- Human review reduces risk but adds queue latency; reserve it for impact, uncertainty, compliance, or irreversible actions.

## Design Review Questions

- Which gateway decisions must be deterministic?
- Which applications are allowed to choose a model directly, and which must use quality tiers only?
- What data classifications are allowed to leave the organization?
- What is the safest degraded behavior when the primary provider is unavailable?
- Which provider failures should open a circuit breaker?
- What evidence must be captured for audit and incident review?
- How will teams prove the gateway reduces risk without becoming a bottleneck?
- How should cost budgets be enforced across tenants, apps, and workflows?

## References

- [OpenAI Structured Outputs](https://platform.openai.com/docs/guides/structured-outputs)
- [OWASP Top 10 for Large Language Model Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)
- [OpenTelemetry Semantic Conventions for Generative AI](https://opentelemetry.io/docs/specs/semconv/gen-ai/)
- [Google SRE: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
