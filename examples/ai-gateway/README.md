# AI Gateway Example

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This example implements a small, dependency-light AI gateway that demonstrates the core production controls from blueprint `BP-24`.

It is intentionally not a model wrapper. The gateway owns deterministic control decisions around identity, policy, routing, budget, cache, fallback, audit, and response shape.

## What It Demonstrates

- tenant and app identity headers
- required execution scope
- model allowlists
- quality-tier routing
- token budget checks
- simple PII and high-risk policy detection
- provider abstraction
- primary provider plus fallback provider
- response cache
- audit log emission
- structured gateway response
- dependency-light HTTP adapter

## Module Map

```text
app/
  main.py              stdlib HTTP adapter with POST /v1/gateway/chat
  service.py           gateway orchestration
  schemas.py           request, response, route, usage, policy dataclasses
  config.py            routes, tenant policy, default configuration
  auth.py              header-based identity validation
  policy.py            pre-request and post-response policy checks
  budget.py            token estimation, budget checks, cost estimation
  routing.py           route selection and fallback route lookup
  cache.py             tenant-aware response cache
  audit.py             in-memory audit event writer
  telemetry.py         trace ID and timing helpers
  providers/
    base.py            provider protocol and error type
    mock.py            deterministic mock provider
    aws_bedrock.py     optional AWS Bedrock Converse adapter example
    oci_generative_ai.py optional OCI Generative AI chat adapter example
tests/
  test_gateway.py      unittest coverage for core gateway behavior
  test_http_app.py     smoke coverage for HTTP endpoints and workbench assets
```

## Recommended Code Reading Path

Start with the flow before reading every helper module:

1. `web/app.js`: see what payload the browser workbench sends to the gateway.
2. `app/main.py`: follow `GatewayHandler.do_POST()` to see the HTTP boundary.
3. `app/schemas.py`: read the request and response dataclasses.
4. `app/service.py`: read `GatewayService.handle()` from top to bottom. This is the main architecture flow.
5. `app/auth.py`, `app/policy.py`, `app/routing.py`, `app/budget.py`, and `app/cache.py`: inspect each control gate after you understand the service flow.
6. `app/providers/mock.py`: see how provider adapters hide model-specific behavior from the gateway.
7. `app/providers/aws_bedrock.py` and `app/providers/oci_generative_ai.py`: compare two real cloud API adapter shapes.
8. `app/audit.py`: see what decision evidence is recorded.
9. `tests/test_gateway.py`: connect each behavior scenario to an executable test.

Use the code calling sequence diagram with this reading path:

- [Code Calling Sequence](../../docs/diagrams/ai-gateway/code-calling-sequence.md)
- [HTML Diagram Viewer](../../docs/diagrams/ai-gateway/diagrams.html)

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)

## Blueprint Labs

| Blueprint | Lab | Purpose |
| --- | --- | --- |
| `BP-06` | [Real-time AI Recommendation](labs/bp-06-real-time-recommendation/) | Online features, candidate retrieval, eligibility filters, ranking, fallback, audit, and idempotent replay. |
| `BP-16` | [Latency Quality Router](labs/bp-16-latency-vs-quality/) | Task profiles, latency budgets, quality-depth reduction, validation, provider fallback, and quality trade-offs. |
| `BP-17` | [LLM Caching Strategies](labs/bp-17-llm-caching-strategies/) | Exact cache, semantic-style cache, TTL, bypass rules, invalidation, audit, and idempotency. |
| `BP-18` | [Rate Limiting and Cost Management](labs/bp-18-rate-limiting-cost-management/) | Tenant plans, request windows, token cost estimates, budget reservations, warnings, audit, and idempotency. |
| `BP-19` | [Failover and Fallback](labs/bp-19-failover-fallback/) | Primary routes, provider health, circuit breaking, fallback routing, degraded responses, audit, and idempotency. |
| `BP-20` | [High Availability and Fault Tolerance](labs/bp-20-high-availability-fault-tolerance/) | Zone-aware instances, critical dependency gates, degraded dependencies, retry, unavailable outcomes, audit, and idempotency. |
| `BP-21` | [Graceful Degradation](labs/bp-21-graceful-degradation/) | Model-unavailable fallback ladder with cache, template, review queue, unavailable status, audit, and idempotency. |
| `BP-22` | [Multi-region AI Deployment](labs/bp-22-multi-region-ai-deployment/) | Residency filtering, regional health, replication lag, latency selection, cross-region failover, audit, and idempotency. |
| `BP-26` | [AI Capacity Planning](labs/bp-26-ai-capacity-planning/) | Workload forecasts, token demand, concurrency, provider quota, replica sizing, recommendations, audit, and idempotency. |
| `BP-36` | [Real-time Transcription](labs/bp-36-real-time-transcription/) | Stream admission, chunk ordering, latency degradation, partial/final transcripts, audit, and idempotency. |

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/ai-gateway/tests
```

Expected result:

```text
Ran 11 tests
OK
```

## Run the Demo Server

From the repository root:

```bash
PYTHONPATH=examples/ai-gateway python3 -m app.main
```

The server listens on:

```text
http://127.0.0.1:8088
```

Health check:

```bash
curl http://127.0.0.1:8088/health
```

Open the learning workbench:

```text
http://127.0.0.1:8088/
```

The workbench shows the gateway flow for happy path, budget denial, model denial, human review, provider fallback, and cache-hit scenarios.

Example request:

```bash
curl -X POST http://127.0.0.1:8088/v1/gateway/chat \
  -H "Authorization: Bearer test-token" \
  -H "X-Tenant-Id: tnt_demo" \
  -H "X-App-Id: support-console" \
  -H "X-Scopes: organization-ai-gateway:execute" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "tnt_demo",
    "user_id": "usr_1",
    "request_id": "req_demo_1",
    "input": {
      "task": "summarize this support conversation",
      "content": "Customer asked for order status and refund timing."
    },
    "options": {
      "quality_tier": "standard",
      "allow_degraded": true,
      "cache_mode": "read_write",
      "max_output_tokens": 200
    }
  }'
```

## Behavior Examples

Budget denial:

- set a tenant's `remaining_tokens` below the estimated request size
- gateway returns `policy_denied` with reason `budget_exhausted`

Model allowlist denial:

- tenant `tnt_restricted` requests `mock-large`
- gateway returns `policy_denied` with reason `model_not_allowed`

Human review:

- prompt contains `medical diagnosis`
- gateway returns `waiting_review`
- provider is not called

Fallback:

- content contains `simulate-provider-failure`
- primary mock provider raises an error
- gateway routes to `mock-fallback` and returns `degraded`

Cache hit:

- repeat the same request under the same tenant, app, route, model, and policy version
- second response returns `cached=true`
- provider call count does not increase

## Related Blueprint and Pattern

- [BP-24 AI Gateway/Proxy](../../docs/blueprints/bp-24-ai-gateway-proxy.md)
- [BP-17 LLM caching strategies](../../docs/blueprints/bp-17-llm-caching-strategies.md)
- [BP-18 Rate limiting and cost management](../../docs/blueprints/bp-18-rate-limiting-cost-management.md)
- [BP-19 Failover and fallback](../../docs/blueprints/bp-19-failover-fallback.md)
- [BP-20 High availability and fault tolerance](../../docs/blueprints/bp-20-high-availability-fault-tolerance.md)
- [BP-21 Graceful degradation](../../docs/blueprints/bp-21-graceful-degradation.md)
- [BP-22 Multi-region AI deployment](../../docs/blueprints/bp-22-multi-region-ai-deployment.md)
- [BP-26 AI capacity planning](../../docs/blueprints/bp-26-ai-capacity-planning.md)
- [BP-36 Real-time transcription](../../docs/blueprints/bp-36-real-time-transcription.md)
- [BP-06 Real-time AI Recommendation Lab](labs/bp-06-real-time-recommendation/)
- [BP-16 Latency vs Quality Lab](labs/bp-16-latency-vs-quality/)
- [AI Gateway Pattern](../../docs/patterns/ai-gateway.md)
- [Logical Diagram](../../docs/diagrams/ai-gateway/logical.md)
- [Physical Diagram](../../docs/diagrams/ai-gateway/physical.md)
- [Runtime Sequence](../../docs/diagrams/ai-gateway/runtime-sequence.md)

## HTTP Endpoints

```text
GET  /                         learning workbench
GET  /health                   health check
GET  /v1/gateway/config        route, tenant, policy configuration
GET  /v1/gateway/audit         recent audit events
POST /v1/gateway/chat          gateway execution
```

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
