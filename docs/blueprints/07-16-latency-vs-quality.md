# 7.16 Design for Latency vs Quality Trade-offs in AI Systems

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
| ID | 7.16 |
| Area | Platform Ops |
| Difficulty | Medium |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

AI systems need explicit decisions about how much work to do per request. A product autocomplete, safety classifier, support answer, legal summary, and deep reasoning workflow should not all use the same model, retrieval depth, validation path, timeout, and fallback behavior.

This blueprint defines a production architecture for balancing latency and quality. The platform receives a request with a task, risk tier, latency budget, quality tier, and tenant context. It then chooses the right path: cached response, small model, large model, deeper retrieval, reranking, validation, asynchronous execution, degraded output, or human review.

The core idea is:

> Latency and quality are not one global trade-off. They are policy decisions made per task, tenant, risk tier, and user experience.

Working assumption:

- mixed traffic from 100 ms classification to 8 second deep reasoning
- 95th percentile (P95) latency objective defined per task type
- route policy chooses model, retrieval depth, validation depth, and fallback behavior
- quality is measured through offline evaluation and production telemetry, not only user feedback

## Problem Definition

The system must decide how much quality work to perform before returning a result. Quality work includes larger model calls, retrieval, reranking, tool use, citation checks, schema validation, safety review, and repair attempts. Each improves answer quality or risk control, but each consumes latency budget and cost.

A naive design sends every request through the same high-quality path. That fails because:

- simple tasks become unnecessarily slow and expensive
- tail latency grows because every request competes for scarce model capacity
- users abandon interactive workflows when latency is unpredictable
- low-risk tasks consume resources needed by high-risk workflows
- fallback behavior becomes accidental instead of policy-defined

The opposite naive design sends every request through the fastest model. That fails because:

- high-impact outputs may be unsupported, unsafe, or ungrounded
- ambiguous prompts do not get enough retrieval or validation
- production teams cannot explain why quality regressed
- compliance-sensitive workflows lack evidence, audit, or review

The architecture must make the trade-off explicit, observable, and testable.

## Core Requirements

### Functional Requirements

- Accept authenticated requests with tenant, user, app, task type, risk tier, quality tier, latency budget, idempotency key, and request ID.
- Classify or map each request to a task profile such as `classification`, `draft`, `grounded_answer`, `deep_reasoning`, or `regulated_decision`.
- Select model route, retrieval depth, reranking depth, validation depth, cache policy, timeout budget, and fallback behavior.
- Support fast paths for deterministic cache hits, simple classification, extraction, and low-risk summaries.
- Support deeper paths for grounded answers, source conflicts, regulated workflows, and irreversible decisions.
- Enforce timeout budgets for each stage: gateway, context, retrieval, model, validation, audit, and total request.
- Return structured output showing route decision, quality controls used, degraded state, confidence, reason codes, and trace ID.
- Persist audit and telemetry records with route, model, policy version, latency, cost, quality signals, and fallback state.
- Route work to asynchronous queues when quality work cannot fit inside the synchronous latency budget.

### Non-Functional Requirements

- 95th percentile (P95) latency must be defined per route, not only globally.
- Fast routes should avoid expensive context loading, large models, and multi-step repair.
- High-quality routes should be allowed higher latency only when task value and risk justify it.
- Request routing overhead should remain small compared with model latency.
- Every model, prompt, schema, route policy, and evaluation dataset should be versioned.
- Tenant, user, and source-system boundaries must be enforced before retrieval or model invocation.
- Degraded behavior must be explicit: cached answer, smaller model, partial answer, async continuation, or human review.
- Observability must separate routing latency, retrieval latency, model latency, validation latency, and queue latency.
- Evaluation must measure both quality and latency so teams do not optimize one blindly.

## Logical Architecture

No dedicated diagram package exists yet for this blueprint.

```text
Client request
  -> Application Programming Interface (API) gateway
  -> Identity, tenant, and policy boundary
  -> Task profile resolver
  -> Latency budget allocator
  -> Route planner
  -> Cache lookup
  -> Context and retrieval path
  -> Model gateway
  -> Validation and quality gate
  -> Fallback, degraded result, async queue, or review
  -> Audit, telemetry, and evaluation sampling
  -> Structured response
```

Conceptually, the request does not ask for a model directly. It asks for an outcome under constraints. The platform decides how much quality work is appropriate.

Example:

| Request | Latency Goal | Quality Work |
| --- | ---: | --- |
| Spam classification | 100-300 ms | small classifier, no retrieval, strict timeout |
| Autocomplete | 200-700 ms | small model, cache, short output |
| Support answer | 2-4 seconds | retrieval, citations, standard model, validation |
| Legal summary | 8-30 seconds | deeper retrieval, reranking, large model, citations, review option |
| Regulated decision | async or review | full audit, policy gate, human approval |

## Technical Architecture

```text
Clients
  Product applications, agents, batch jobs, analyst tools

Edge
  Application Programming Interface (API) gateway, authentication, rate limits, request size limits

Decision Layer
  Task profile resolver
  Risk tier classifier
  Latency budget allocator
  Route planner
  Policy engine

Execution Layer
  Cache manager
  Context service
  Retriever and reranker
  Model gateway
  Validation layer
  Async queue
  Review queue

Data Stores
  Route profile store
  Policy store
  Prompt and schema registry
  Evaluation registry
  Cost ledger
  Trace and audit stores

Operations
  Provider benchmarks
  Quality reports
  Service Level Objective dashboards
  Cost reports
  Regression gates
```

The route planner is the central decision point. It receives a normalized request plus identity, policy, and budget context. It returns an execution plan such as:

- `fast_cache`: return a policy-eligible cached response
- `fast_model`: use a small model with strict output limits
- `standard_grounded`: retrieve top sources, use standard model, require citations
- `deep_quality`: retrieve more sources, rerank, use larger model, run validation
- `async_deep_quality`: enqueue slow work and return accepted status
- `review_required`: route to human review before final result

## Route Profiles

Route profiles keep latency and quality decisions out of scattered application code.

| Profile | Typical Use | 95th Percentile Target | Model Path | Retrieval | Validation | Fallback |
| --- | --- | ---: | --- | --- | --- | --- |
| `interactive_fast` | autocomplete, classification | 300 ms | small model or classifier | none | schema only | cached or empty result |
| `standard` | product assistant response | 3 seconds | standard model | top 3-5 chunks | schema, safety | smaller model or cached result |
| `grounded_quality` | enterprise RAG answer | 6 seconds | standard or large model | top 5-10 chunks plus rerank | citations, grounding | needs review or no answer |
| `deep_reasoning` | analysis, planning | 8-30 seconds | large model | optional deep context | schema, consistency | async continuation |
| `regulated` | legal, medical, finance | async/review | approved model only | full lineage | citations, policy, review | human review |

Applications should usually request a quality tier or task type, not a specific model. Direct model selection should be reserved for platform-owned services or reviewed experiments.

## Reference Implementation Shape

The runnable reference lab lives in [examples/ai-gateway/labs/07-16-latency-quality-router](../../examples/ai-gateway/labs/07-16-latency-quality-router/) and follows the learning style used by [examples/ai-gateway](../../examples/ai-gateway/): small runnable modules, typed contracts, deterministic control gates, teaching comments, behavior tests, and a production-hardening reference.

```text
examples/ai-gateway/labs/07-16-latency-quality-router/
  README.md                 quick start, behavior examples, run/test commands
  IMPLEMENTATION_GUIDE.md   code navigation path and calling sequence
  PRODUCTION_HARDENING.md   production options and trade-offs
  production_reference.py   commented production contracts
  app/
    main.py                 HTTP adapter with POST /v1/ai-routing/decide
    service.py              orchestration and control gates
    schemas.py              request, route decision, latency, quality dataclasses
    profiles.py             route profiles and task-profile resolver
    policy.py               tenant, data classification, risk, and cache policy
    budget.py               latency budget allocator and cost budget checks
    routing.py              route selection, provider health, fallback lookup
    cache.py                tenant-aware response and prompt-prefix cache
    retrieval.py            optional context-depth selector
    validation.py           schema, citation, grounding, and safety checks
    audit.py                route decision and quality evidence audit writer
    telemetry.py            trace IDs, timings, and metrics helpers
    providers/
      base.py               provider protocol and normalized error type
      mock.py               deterministic fast/standard/slow provider
      aws_bedrock.py        optional AWS Bedrock Converse adapter
      oci_generative_ai.py  optional OCI Generative AI chat adapter
  tests/
    test_latency_quality.py behavior tests for routing and degradation
    test_http_app.py        smoke tests for HTTP endpoints
    test_cloud_providers.py fake-client tests for AWS and OCI request shapes
```

Recommended code reading path for that example:

1. `app/main.py`: see how raw HTTP becomes a typed routing request.
2. `app/schemas.py`: understand the route decision, latency budget, and quality result contracts.
3. `app/service.py`: read the main `handle()` method top to bottom.
4. `app/profiles.py`: see how task type and risk tier map to a route profile.
5. `app/budget.py`: see how total latency budget is split across cache, retrieval, model, validation, and audit.
6. `app/providers/aws_bedrock.py` and `app/providers/oci_generative_ai.py`: see how the provider-neutral route contract maps to concrete cloud APIs.
6. `app/routing.py`: see how model route, provider health, cost, and fallback are selected.
7. `app/cache.py`, `app/retrieval.py`, and `app/validation.py`: inspect optional quality work after the core flow is clear.
8. `tests/test_latency_quality.py`: connect every architecture branch to an executable behavior.

The main service method should expose these gates, similar to `GatewayService.handle()` in the AI Gateway example:

| Gate | Purpose | Example Outcome |
| --- | --- | --- |
| Gate 1: identity and policy | Validate tenant, app, scopes, data class, and risk tier. | Deny `regulated` data on unapproved provider route. |
| Gate 2: task profile | Map request to `interactive_fast`, `standard`, `grounded_quality`, or `regulated`. | Support Q&A gets `grounded_quality`; autocomplete gets `interactive_fast`. |
| Gate 3: latency budget | Allocate remaining milliseconds across cache, retrieval, model, validation, and audit. | Skip reranking when only 800 ms remains. |
| Gate 4: route selection | Pick model/provider route using profile, health, quality, cost, and policy. | Choose small model for low-risk classification. |
| Gate 5: cache and context | Return cache hit or retrieve only the permitted context depth. | Serve repeated low-risk answer from tenant-scoped cache. |
| Gate 6: provider and validation | Call provider, validate output, repair only when policy and budget allow. | Route ungrounded answer to `no_answer` or review. |
| Gate 7: audit and telemetry | Record route decision, latency slices, quality controls, cost, and reason codes. | Emit `ai.quality_latency.degraded` with trace ID. |

Behavior scenarios should be part of the example test suite:

| Scenario | Expected Behavior |
| --- | --- |
| Fast classification | Uses `interactive_fast`, no retrieval, small timeout, completed response. |
| Grounded answer | Uses retrieval, citations, standard model, and citation validation. |
| Cache hit | Repeated eligible request returns from tenant-scoped cache and skips provider call. |
| Latency budget exhausted | Skips optional rerank or returns `degraded` with reason code. |
| High-risk request | Requires stricter validation or review before returning final output. |
| Provider timeout | Uses fallback route only if the selected profile allows degraded behavior. |
| Quality regression policy | Candidate route policy is blocked by evaluation gate. |

Minimum tests should prove:

- route profile selection is deterministic
- provider is not called for policy denial
- cache key includes tenant, app, profile, model route, prompt hash, and policy version
- latency budget allocation changes execution depth
- fallback is explicit and visible in the response
- validation failures do not silently return unsafe output
- audit is written for completed, denied, degraded, and review outcomes
- evaluation gates block route-policy regressions

## Runtime Flow

1. Client sends a request with identity, tenant, app ID, task payload, idempotency key, quality tier, and latency budget.
2. Application Programming Interface (API) gateway authenticates the caller, enforces request size limits, and creates the root trace.
3. Policy engine checks tenant authorization, data classification, model eligibility, cache eligibility, and risk tier.
4. Task profile resolver maps the request to a route profile.
5. Latency budget allocator divides total budget across cache, retrieval, model, validation, audit, and fallback.
6. Route planner selects a route using task profile, risk tier, budget, provider health, tenant policy, and cost limits.
7. Cache manager returns a policy-eligible cached response when available.
8. Context service retrieves only the context depth allowed by the route and remaining budget.
9. Model gateway calls the selected model with route-specific timeout, token limit, prompt version, and schema.
10. Validation layer checks schema, citation requirements, safety rules, and route-specific quality thresholds.
11. If validation fails and budget remains, one repair or fallback path may run when policy allows.
12. If synchronous budget is exhausted, the system returns a degraded result, queues async work, or routes to review.
13. Audit, metrics, traces, cost ledger, and evaluation sampling records are written.
14. Client receives a structured response with status, route, quality controls, latency, cost, trace ID, and reason codes.

## Offline Pipeline

The offline pipeline makes the online route planner trustworthy.

- Benchmark providers and models by task type, quality score, cost, latency, and error rate.
- Build route profiles from measured data instead of assumptions.
- Generate golden datasets for each task profile and risk tier.
- Re-run evaluation before changing prompt versions, model versions, retrieval depth, reranking, or validation rules.
- Publish signed route policy snapshots to online services.
- Sample production traces for quality review, latency analysis, and regression coverage.
- Produce weekly cost-quality-latency reports by tenant, app, route, model, and workflow.

Example route policy artifact:

```json
{
  "version": "latency-quality-policy-2026-06",
  "profiles": {
    "interactive_fast": {
      "p95_target_ms": 300,
      "max_model_timeout_ms": 200,
      "max_output_tokens": 64,
      "allow_retrieval": false,
      "allow_repair": false
    },
    "grounded_quality": {
      "p95_target_ms": 6000,
      "max_model_timeout_ms": 4000,
      "max_output_tokens": 700,
      "retrieval_top_k": 8,
      "rerank_top_k": 5,
      "require_citations": true
    }
  }
}
```

## Data Model

```sql
CREATE TABLE ai_route_profile (
  profile_id TEXT PRIMARY KEY,
  task_type TEXT NOT NULL,
  risk_tier TEXT NOT NULL,
  p95_target_ms INTEGER NOT NULL,
  max_total_timeout_ms INTEGER NOT NULL,
  max_model_timeout_ms INTEGER NOT NULL,
  retrieval_top_k INTEGER NOT NULL DEFAULT 0,
  rerank_top_k INTEGER NOT NULL DEFAULT 0,
  validation_level TEXT NOT NULL,
  fallback_mode TEXT NOT NULL,
  policy_version TEXT NOT NULL,
  enabled BOOLEAN NOT NULL
);

CREATE TABLE ai_route_decision (
  decision_id UUID PRIMARY KEY,
  request_id TEXT NOT NULL,
  tenant_id TEXT NOT NULL,
  app_id TEXT NOT NULL,
  task_type TEXT NOT NULL,
  risk_tier TEXT NOT NULL,
  requested_quality_tier TEXT NOT NULL,
  selected_profile_id TEXT NOT NULL REFERENCES ai_route_profile(profile_id),
  selected_model_route TEXT NOT NULL,
  latency_budget_ms INTEGER NOT NULL,
  estimated_cost_usd NUMERIC(12,6),
  reason_codes JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE ai_latency_sample (
  sample_id UUID PRIMARY KEY,
  request_id TEXT NOT NULL,
  profile_id TEXT NOT NULL,
  cache_latency_ms INTEGER,
  retrieval_latency_ms INTEGER,
  rerank_latency_ms INTEGER,
  model_latency_ms INTEGER,
  validation_latency_ms INTEGER,
  total_latency_ms INTEGER NOT NULL,
  status TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE ai_quality_sample (
  sample_id UUID PRIMARY KEY,
  request_id TEXT NOT NULL,
  profile_id TEXT NOT NULL,
  prompt_version TEXT NOT NULL,
  model_version TEXT NOT NULL,
  schema_version TEXT NOT NULL,
  quality_score NUMERIC(5,4),
  groundedness_score NUMERIC(5,4),
  citation_score NUMERIC(5,4),
  user_correction BOOLEAN,
  evaluator_version TEXT,
  created_at TIMESTAMPTZ NOT NULL
);
```

## API, Tool, and Event Contracts

Request:

```http
POST /v1/ai-routing/decide
Authorization: Bearer <token>
X-Tenant-Id: <tenant_id>
X-App-Id: <app_id>
Idempotency-Key: <tenant_id>:<request_hash>:<workflow_version>
```

```json
{
  "tenant_id": "tnt_123",
  "user_id": "usr_456",
  "request_id": "req_2026_001",
  "task": {
    "type": "grounded_answer",
    "content": "What is the refund window for enterprise support?",
    "source_refs": ["kb://refund-policy"]
  },
  "constraints": {
    "latency_budget_ms": 3000,
    "quality_tier": "standard",
    "max_cost_usd": 0.02,
    "allow_degraded": true
  },
  "risk": {
    "tier": "medium",
    "data_classification": "internal"
  }
}
```

Response:

```json
{
  "request_id": "req_2026_001",
  "status": "completed",
  "route_decision": {
    "profile_id": "standard",
    "model_route": "standard-general",
    "retrieval_top_k": 5,
    "validation_level": "schema_and_citations",
    "reason_codes": ["standard_latency_budget", "medium_risk_grounding_required"]
  },
  "latency": {
    "budget_ms": 3000,
    "actual_ms": 2140,
    "retrieval_ms": 180,
    "model_ms": 1720,
    "validation_ms": 90
  },
  "quality": {
    "citations_required": true,
    "grounding_checked": true,
    "confidence": 0.86
  },
  "observability": {
    "trace_id": "trace_123",
    "policy_version": "latency-quality-policy-2026-06"
  }
}
```

Events:

- `ai.quality_latency.requested`
- `ai.quality_latency.route_selected`
- `ai.quality_latency.cache_hit`
- `ai.quality_latency.degraded`
- `ai.quality_latency.async_queued`
- `ai.quality_latency.completed`
- `ai.quality_latency.failed`

Idempotency rule:

The same idempotency key returns the original terminal result or current run status without duplicating model calls, tool calls, cost ledger entries, or asynchronous jobs.

## Failure Handling

- If provider latency exceeds the route timeout, stop the call and use the route's fallback behavior.
- Retry only transient errors and only when enough latency budget remains.
- Do not retry deterministic policy denials, authorization failures, malformed requests, or schema-invalid inputs.
- If retrieval is slow and not required by policy, return a lower-context degraded answer with reason code `retrieval_budget_exhausted`.
- If retrieval is required and cannot finish, return `needs_review`, `async_queued`, or `no_answer` depending on risk tier.
- If validation fails, attempt one repair only for non-regulated workflows and only when budget remains.
- If the audit or cost ledger write fails, fail closed for regulated workflows and queue recovery for low-risk workflows.
- If all routes are unhealthy, return a typed degraded status instead of silently using an unapproved provider.

## Security, Privacy, and Policy

- Identity, tenant, app ID, user ID, scopes, and data classification must be resolved before route selection.
- Cache lookup must happen after tenant and policy checks so one tenant cannot receive another tenant's answer.
- Route policies must define which data classes can be sent to which providers, models, and regions.
- Prompt and response payloads should be redacted or hashed in logs unless retention policy explicitly allows raw text.
- Retrieved content should be treated as untrusted input and labeled separately from system instructions.
- High-impact, regulated, or irreversible workflows require stricter validation and may require human review.
- Policy reason codes should explain route choices, denials, degradation, and review decisions.

## Observability

Root span attributes:

- `tenant.id`
- `app.id`
- `ai.request_id`
- `ai.task_type`
- `ai.risk_tier`
- `ai.quality_tier`
- `ai.route_profile`
- `ai.model_route`
- `ai.policy_version`
- `ai.degraded`

Core latency metrics:

- `ai.request.latency_ms`
- `ai.routing.latency_ms`
- `ai.cache.latency_ms`
- `ai.retrieval.latency_ms`
- `ai.rerank.latency_ms`
- `ai.model.latency_ms`
- `ai.validation.latency_ms`
- `ai.queue.wait_ms`

Core quality and cost metrics:

- `ai.quality.score`
- `ai.groundedness.score`
- `ai.citation.accuracy`
- `ai.user_correction.rate`
- `ai.fallback.rate`
- `ai.degraded.rate`
- `ai.cache.hit_rate`
- `ai.cost.usd_by_route`
- `ai.tokens.by_route`

Useful Service Level Objectives:

- 95th percentile (P95) latency by route profile
- 99th percentile (P99) latency for high-impact workflows
- completion rate by route profile
- degradation rate under provider failure
- quality score by task type
- audit write success rate
- cost per successful task

Alerts should page only when user impact is clear: error-budget burn, provider outage, cost spike, audit failure, or high-impact route quality regression. Low-severity quality drift should create evaluation backlog, not wake up the on-call engineer.

## Evaluation

Evaluation must measure the combined result: quality, latency, safety, and cost.

- Golden datasets should be grouped by task profile and risk tier.
- Each route should have minimum quality thresholds and maximum latency budgets.
- Regression tests should compare candidate route policies against baseline route policies.
- Load tests should measure route planner overhead separately from provider latency.
- Replay tests should sample production traces and verify that new route policies choose acceptable paths.
- Human-reviewed samples should calibrate any Large Language Model judge used for quality scoring.
- Cost regression tests should calculate cost per successful task, not only cost per token.

Regression gates should block rollout when:

- 95th percentile (P95) latency exceeds route budget by more than the approved tolerance
- quality drops by more than the allowed percentage for a route
- safety or policy violations increase
- fallback rate increases without an understood provider incident
- cost per successful task increases beyond approved threshold
- a route sends a data class to an unapproved provider or region

## Cost and Latency Trade-Offs

- Large models improve reasoning but increase cost and tail latency; reserve them for workflows that need them.
- Smaller models are better for classification, extraction, autocomplete, and draft generation.
- More retrieval improves grounding but increases latency; use deeper retrieval for ambiguous or high-risk tasks.
- Reranking improves relevance but should be bounded by top-k and timeout.
- Structured output validation reduces downstream errors but can add repair latency.
- Longer cache time-to-live reduces cost and latency but increases staleness risk.
- Synchronous execution improves user feedback but should have strict timeout limits.
- Asynchronous execution is better for deep analysis, batch enrichment, and low-priority quality work.
- Human review improves risk control but adds queue latency; reserve it for impact, uncertainty, compliance, or irreversible action.

## Design Review Questions

- Which task profiles need fast responses, and which can tolerate slower high-quality paths?
- Who is allowed to request a specific model instead of a quality tier?
- Which quality controls are mandatory for each risk tier?
- What is the safest degraded result for each route profile?
- Which failures should retry, and which should fail fast?
- How much latency budget is reserved for validation and audit?
- What metrics prove that a route policy improves user outcomes instead of only reducing cost?
- How will route, prompt, model, and evaluation versions be rolled back?

## References

- [Google Site Reliability Engineering: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/)
- [OpenAI Prompt Caching](https://platform.openai.com/docs/guides/prompt-caching)
- [OpenAI Structured Outputs](https://platform.openai.com/docs/guides/structured-outputs)
- [OpenTelemetry Semantic Conventions for Generative AI](https://opentelemetry.io/docs/specs/semconv/gen-ai/)
- [AI Gateway pattern](../patterns/ai-gateway.md)
- [Cost and Latency Management pattern](../patterns/cost-and-latency.md)
