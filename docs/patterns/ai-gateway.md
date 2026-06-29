# AI Gateway

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

An AI gateway centralizes model access so application teams can use AI capabilities without each team independently solving provider credentials, routing, policy, cost, observability, and fallback.

## When To Use This Pattern

Use an AI gateway when:

- multiple applications need LLM access
- model usage must be governed by policy
- cost must be attributed by tenant, app, workflow, model, or provider
- teams need provider fallback without changing product code
- prompts, schemas, and model routes need versioning
- regulated or sensitive data may enter AI workflows
- platform teams need unified observability and incident response

Avoid making the gateway too intelligent. The gateway should mediate model calls and enforce deterministic controls. It can optionally classify prompts, but it should not become the business workflow engine for every application.

## Core Responsibilities

| Responsibility | Description |
| --- | --- |
| Authentication and authorization | Validate caller identity, scopes, tenant, and app access before model invocation. |
| Provider abstraction | Present one internal API while supporting multiple providers and internal models. |
| Model routing | Select route by quality tier, risk tier, latency budget, cost budget, allowlist, and provider health. |
| Policy enforcement | Block disallowed content, models, tenants, data classes, or workflows. |
| Budget and quota enforcement | Track and enforce token and cost limits by tenant, app, workflow, or user. |
| Caching | Cache eligible requests or prompt prefixes while respecting tenant and policy boundaries. |
| Fallbacks | Route to fallback provider, smaller model, cached response, async queue, or review. |
| Structured output | Validate response format, schema, and required metadata. |
| Audit logging | Record route, policy decision, model, provider, hashes, usage, and trace ID. |
| Observability | Emit traces, metrics, logs, SLOs, and cost reports. |

## Reference Flow

[Logical architecture diagram](../diagrams/ai-gateway/logical.md)  
[Physical architecture diagram](../diagrams/ai-gateway/physical.md)  
[Runtime sequence diagram](../diagrams/ai-gateway/runtime-sequence.md)

```text
Client
  -> Gateway API
  -> Auth and tenant validation
  -> Request normalization
  -> Policy check
  -> Budget and rate check
  -> Route planner
  -> Cache lookup
  -> Provider adapter
  -> Response validation
  -> Cost ledger
  -> Audit and telemetry
  -> Structured response
```

## Route Planner

The route planner chooses a provider/model route using deterministic input:

- tenant and app
- requested model or quality tier
- risk tier
- allowed model list
- latency budget
- token budget
- provider health
- cache policy
- data classification
- fallback permission

Example route types:

| Route | Use Case | Typical Controls |
| --- | --- | --- |
| `fast` | autocomplete, classification, small summaries | small model, low timeout, strict token cap |
| `standard` | normal product requests | default model, normal timeout, fallback enabled |
| `premium` | complex reasoning | larger model, higher cost, tighter policy |
| `restricted` | sensitive data | approved provider only, logging redaction, no cache |
| `review` | high-risk workflows | no direct model action or reviewer required |

## Policy Boundary

The gateway should enforce policy before provider invocation.

Common checks:

- caller has required scope
- tenant matches authenticated identity
- app is allowed to use requested quality tier
- requested model is in allowlist
- data classification can be sent to selected provider
- request does not contain blocked secrets or regulated data
- cache mode is allowed for the request class
- output destination is approved

Policy decisions should return reason codes, not just booleans.

## Budget and Cost Controls

Budget controls should run before provider invocation and ledger updates should run after provider completion.

Common dimensions:

- tenant
- app
- user
- workflow
- route
- provider
- model
- day/month billing window

Cost controls should support:

- estimated token check before the call
- actual token reconciliation after the call
- soft warning thresholds
- hard deny thresholds
- per-route budget caps
- anomaly alerts for usage spikes

## Caching Strategy

Useful cache types:

- response cache for deterministic, low-risk prompts
- prompt-prefix cache for repeated system prompts and tool schemas
- embedding or retrieval cache for RAG systems
- provider health cache for routing decisions

Cache keys should include:

- tenant ID
- app ID
- route ID
- model
- prompt hash
- policy version
- data classification
- schema version

Never cache sensitive payloads unless policy explicitly allows it.

## Failure Modes

| Failure | Expected Behavior |
| --- | --- |
| Missing auth | Reject before policy or provider call. |
| Tenant mismatch | Reject and audit as policy denial. |
| Model not allowed | Reject with reason code. |
| Budget exhausted | Reject or route to lower-cost path if policy allows. |
| Provider timeout | Retry within budget, then fallback or degrade. |
| Provider outage | Open circuit breaker and route away. |
| Cache unavailable | Continue without cache unless cache is required by workflow. |
| Audit write failure | Fail closed for high-risk requests; queue recovery for low-risk requests. |
| Response schema failure | Attempt one repair route if allowed; otherwise fail typed. |

## Observability

Every gateway request should expose:

- trace ID
- tenant ID
- app ID
- route ID
- provider
- model
- policy version
- status
- latency
- token usage
- cost estimate
- fallback flag
- cache hit flag

Core metrics:

- request count
- routing latency
- provider latency
- policy denied rate
- budget denied rate
- fallback rate
- cache hit rate
- provider error rate
- tokens by tenant
- cost by tenant
- audit write success rate

## Security Notes

- Keep provider credentials out of application teams.
- Redact or hash sensitive prompt and response payloads in logs.
- Treat retrieved content as untrusted input.
- Enforce tenant isolation before cache lookup.
- Keep route and policy changes versioned.
- Require human review for regulated, irreversible, or high-impact workflows.

## Used By

- `BP-16` Latency vs quality trade-offs
- `BP-17` Caching strategies
- `BP-18` Rate limiting and cost management
- `BP-19` Failover and fallback
- `BP-21` Graceful degradation
- `BP-24` Organization-wide AI gateway/proxy
- `BP-27` Multi-tenant chatbot platform
- `BP-35` Multi-agent workflow system

## Reference Implementation

The first runnable implementation for this pattern lives in:

[examples/ai-gateway](../../examples/ai-gateway/)
