# Latency Quality Router Example

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This example implements a small, dependency-light latency-quality router for blueprint `7.16`.

It is intentionally not a model wrapper. The router owns deterministic control decisions around task profiles, latency budgets, model routes, cache, retrieval depth, validation depth, fallback, audit, and response shape.

## What It Demonstrates

- tenant and app identity headers
- required execution scope
- task profile selection
- route profiles for fast, standard, grounded, deep, and regulated work
- latency budget allocation
- quality-depth reduction when the budget is too small
- provider/model route selection
- optional AWS Bedrock and OCI Generative AI provider adapter examples
- tenant-aware response cache
- deterministic context retrieval
- citation and grounding validation
- provider timeout fallback
- human review routing
- structured response and audit events
- dependency-light HTTP adapter and browser workbench

## Module Map

```text
app/
  main.py              stdlib HTTP adapter with POST /v1/ai-routing/decide
  service.py           latency-quality orchestration and control gates
  schemas.py           request, profile, route, latency, quality dataclasses
  config.py            route profiles, tenant policy, provider route config
  auth.py              header-based identity validation
  policy.py            tenant, risk, data class, and review checks
  profiles.py          task-profile resolver
  budget.py            latency budget allocation and cost estimate helpers
  routing.py           model route selection and fallback lookup
  cache.py             tenant/app/profile/model/policy scoped response cache
  retrieval.py         deterministic in-memory context retrieval
  validation.py        citation and grounding checks
  audit.py             in-memory audit event writer
  telemetry.py         trace ID and timing helpers
  providers/
    base.py            provider protocol and normalized error types
    mock.py            deterministic fast/standard/quality provider
    aws_bedrock.py     optional AWS Bedrock Converse adapter example
    oci_generative_ai.py optional OCI Generative AI chat adapter example
tests/
  test_latency_quality.py
  test_http_app.py
  test_cloud_providers.py
web/
  index.html
  styles.css
  app.js
```

## Recommended Code Reading Path

Start with the flow before reading every helper module:

1. `web/app.js`: see the payloads the browser workbench sends.
2. `app/main.py`: follow `LatencyQualityHandler.do_POST()` to see the HTTP boundary.
3. `app/schemas.py`: read the request and response dataclasses.
4. `app/service.py`: read `LatencyQualityService.handle()` from top to bottom.
5. `app/profiles.py`, `app/budget.py`, and `app/routing.py`: inspect how profile, budget, and route decisions are made.
6. `app/cache.py`, `app/retrieval.py`, and `app/validation.py`: inspect the optional quality-work gates.
7. `app/providers/mock.py`: see how provider timeout and deterministic output are simulated.
8. `app/providers/aws_bedrock.py` and `app/providers/oci_generative_ai.py`: compare the real cloud API request shapes.
9. `tests/test_latency_quality.py` and `tests/test_cloud_providers.py`: connect behavior and provider API shapes to executable tests.

Use the code calling sequence diagram with this reading path:

- [Code Calling Sequence](../../../../docs/diagrams/latency-quality-router/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/latency-quality-router/diagrams.html)

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/ai-gateway/labs/07-16-latency-quality-router/tests
```

Expected result:

```text
Ran 14 tests
OK
```

## Optional Cloud Provider Adapters

The default demo uses `MockLatencyProvider` so the lab runs without credentials.

The lab also includes reference adapters for real provider APIs:

- [AWS Bedrock Converse adapter](app/providers/aws_bedrock.py)
- [OCI Generative AI chat adapter](app/providers/oci_generative_ai.py)

These files show how the provider-neutral `ModelProvider.generate()` contract maps to cloud APIs:

- AWS Bedrock Runtime `converse(...)`
- OCI `GenerativeAiInferenceClient.chat(...)`

The tests use fake clients to validate the request shape, so they do not call AWS or OCI.

## Run the Demo Server

From the repository root:

```bash
PYTHONPATH=examples/ai-gateway/labs/07-16-latency-quality-router python3 -m app.main
```

The server listens on:

```text
http://127.0.0.1:8090
```

Health check:

```bash
curl http://127.0.0.1:8090/health
```

Open the learning workbench:

```text
http://127.0.0.1:8090/
```

Example request:

```bash
curl -X POST http://127.0.0.1:8090/v1/ai-routing/decide \
  -H "Authorization: Bearer test-token" \
  -H "X-Tenant-Id: tnt_demo" \
  -H "X-App-Id: support-console" \
  -H "X-Scopes: ai-routing:execute" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "tnt_demo",
    "user_id": "usr_1",
    "request_id": "req_demo_1",
    "task": {
      "type": "grounded_answer",
      "content": "What is the refund window for enterprise support?",
      "source_refs": ["kb://refund-policy"]
    },
    "constraints": {
      "latency_budget_ms": 6000,
      "quality_tier": "premium",
      "allow_degraded": true,
      "cache_mode": "read_write"
    },
    "risk": {
      "tier": "medium",
      "data_classification": "internal"
    }
  }'
```

## Behavior Examples

Fast classification:

- task type is `classification`
- router selects `interactive_fast`
- retrieval is skipped
- fast small model route is used

Grounded answer:

- task type is `grounded_answer`
- router selects `grounded_quality`
- retrieval returns supporting context
- output must include retrieved citations

Cache hit:

- repeat the same eligible request under the same tenant, app, profile, model route, and policy version
- second response returns `cached=true`
- provider call count does not increase

Tight latency budget:

- grounded request asks for only 800 ms
- router skips retrieval and reranking
- response is `degraded` with reason `latency_budget_reduced_quality`

Provider timeout:

- content includes `simulate-provider-timeout`
- primary quality route times out
- fallback route serves the request as `degraded`

Human review:

- prompt includes `medical diagnosis`
- request returns `waiting_review`
- provider is not called

Validation failure:

- content includes `unsupported-claim`
- grounded route receives output without citations
- router returns `failed` with reason `missing_citations`

## Related Blueprint and Pattern

- [7.16 Latency vs Quality](../../../../docs/blueprints/07-16-latency-vs-quality.md)
- [Cost and Latency Management Pattern](../../../../docs/patterns/cost-and-latency.md)
- [AI Gateway Pattern](../../../../docs/patterns/ai-gateway.md)
- [Diagram Package](../../../../docs/diagrams/latency-quality-router/)

## HTTP Endpoints

```text
GET  /                         learning workbench
GET  /health                   health check
GET  /v1/ai-routing/config     profile, route, tenant configuration
GET  /v1/ai-routing/audit      recent audit events
POST /v1/ai-routing/decide     latency-quality route decision and execution
```

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
