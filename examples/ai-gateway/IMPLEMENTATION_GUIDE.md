# AI Gateway Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the AI Gateway example as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and run commands
- [Code Calling Sequence](../../docs/diagrams/ai-gateway/code-calling-sequence.md) for the numbered runtime flow
- [GatewayService.handle()](app/service.py) as the main code path
- [test_gateway.py](tests/test_gateway.py) as executable proof of behavior

## How to Use This Guide

Do not read the files alphabetically. Read the request path first, then inspect the helper modules that support each gate.

Recommended setup:

1. Open this guide.
2. Open [docs/diagrams/ai-gateway/code-calling-sequence.md](../../docs/diagrams/ai-gateway/code-calling-sequence.md).
3. Open [app/service.py](app/service.py).
4. Search the code for `Sequence 01`, `Sequence 05`, `Gate 1`, `Gate 2`, and so on.
5. After each section, run or inspect the matching test in [tests/test_gateway.py](tests/test_gateway.py).

The comments in the code use this format:

```text
Sequence XX: maps code to the code-calling sequence diagram.
Purpose: explains why the method exists.
Gate N: marks an important gateway control decision.
```

## Mental Model

The gateway is not a thin model wrapper. It is a deterministic control plane around model access.

The model provider is intentionally late in the flow. Before the provider is called, the gateway resolves identity, applies policy, selects a route, checks budget, and checks cache. After the provider returns, the gateway validates output, consumes budget, emits a structured response, optionally writes cache, and always writes audit.

The main idea:

```text
Browser request
  -> HTTP adapter
  -> typed request
  -> identity gate
  -> policy gate
  -> route and budget gate
  -> cache gate
  -> provider adapter
  -> post-response policy
  -> response contract
  -> audit event
  -> browser rendering
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [web/app.js](web/app.js) | Browser workbench controller | You want to see the exact payload sent to Python. |
| [app/main.py](app/main.py) | HTTP adapter | You want to see request parsing and response serialization. |
| [app/schemas.py](app/schemas.py) | Request/response contracts | You want to understand the data shape that moves through the gateway. |
| [app/service.py](app/service.py) | Main orchestrator | You want to understand the gateway architecture. |
| [app/auth.py](app/auth.py) | Identity resolution | You want to understand tenant, app, and scope checks. |
| [app/policy.py](app/policy.py) | Pre/post policy | You want to understand model allowlists, blocked terms, PII, and review. |
| [app/routing.py](app/routing.py) | Route selection | You want to understand quality tier, requested model, and fallback lookup. |
| [app/budget.py](app/budget.py) | Token budget and cost | You want to understand preflight budget checks and actual usage consumption. |
| [app/cache.py](app/cache.py) | Response cache | You want to understand tenant/app/route/model/policy scoped caching. |
| [app/providers/mock.py](app/providers/mock.py) | Mock provider adapter | You want to understand provider isolation and fallback simulation. |
| [app/providers/aws_bedrock.py](app/providers/aws_bedrock.py) | Optional AWS Bedrock adapter example. | You want to see how this provider contract maps to a real cloud API. |
| [app/providers/oci_generative_ai.py](app/providers/oci_generative_ai.py) | Optional OCI Generative AI adapter example. | You want to compare OCI SDK model objects with AWS request dictionaries. |
| [app/audit.py](app/audit.py) | Audit event sink | You want to understand what evidence is recorded. |
| [tests/test_gateway.py](tests/test_gateway.py) | Core behavior tests | You want executable examples of each important branch. |
| [tests/test_http_app.py](tests/test_http_app.py) | HTTP smoke tests | You want to verify endpoints and browser assets. |

## First Reading Pass

Read these methods in order:

1. [web/app.js](web/app.js): `sendGatewayRequest()`
2. [app/main.py](app/main.py): `GatewayHandler.do_POST()`
3. [app/schemas.py](app/schemas.py): `GatewayRequest.from_dict()`
4. [app/service.py](app/service.py): `GatewayService.handle()`
5. [app/service.py](app/service.py): `GatewayService._response()`
6. [app/service.py](app/service.py): `GatewayService._audit()`
7. [web/app.js](web/app.js): `renderResponse()` and `renderFlow()`

This gives you the full request lifecycle before you inspect each helper module.

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `web/app.js -> sendGatewayRequest()` | Builds headers, JSON body, and sends `POST /v1/gateway/chat`. | This is the browser side of the gateway contract. |
| 02-03 | `app/main.py -> do_POST()` and `app/schemas.py -> from_dict()` | Converts raw JSON into `GatewayRequest`. | The rest of the gateway works with typed objects, not raw dictionaries. |
| 04 | `app/service.py -> GatewayService.handle()` | Main method; read it top to bottom. | This is where the architecture becomes executable code. |
| 05-06 | `app/auth.py -> resolve_identity()` | Validates bearer token shape, tenant header, app header, and scopes. | Identity must be resolved before policy, routing, cache, or provider calls. |
| 07-08 | `app/policy.py -> evaluate_pre_request()` | Scope, tenant policy, quality tier, model allowlist, blocked terms, review terms, PII. | The gateway blocks or pauses risky requests before model execution. |
| 09a-11a | `app/service.py -> _response()` and `_audit()` | Early terminal path for denied or review-required requests. | Even rejected requests return structured responses and audit records. |
| 09b-10b | `app/routing.py -> RoutePlanner.select_route()` | Requested model wins; otherwise route by quality tier. | Applications ask for capability; gateway chooses the provider route. |
| 11b | `app/budget.py -> estimate_request_tokens()` and `check_budget()` | Preflight token estimate compared with tenant remaining budget. | The gateway stops expensive requests before spending provider tokens. |
| 12b-16c | `app/cache.py -> key()` and `get()` | Cache key includes tenant, app, route, model, policy version, task, content, output limit. | Cached model output must not cross tenant or policy boundaries. |
| 13d-18d | `app/providers/mock.py -> generate()` | Deterministic provider result or simulated failure. | Provider-specific behavior is hidden behind a small adapter. |
| 14d-17d | `app/service.py -> except ProviderError` and `routing.py -> fallback_route()` | Primary route failure can degrade to fallback when allowed. | Fallback is explicit, routed, and visible in the response. |
| 19d-20d | `app/policy.py -> evaluate_post_response()` | Validates generated output before returning it. | Gateways should protect the output path, not only the input path. |
| 21d | `app/budget.py -> consume_budget()` | Actual token usage is subtracted after provider response. | Preflight estimate prevents overspend; actual usage updates accounting. |
| 22d | `app/service.py -> _response()` | Builds `GatewayResponse` with status, route, usage, cost, observability, and decision flow. | One response shape makes all outcomes easy for clients to consume. |
| 23d | `app/cache.py -> set()` | Only successful completed responses are cached. | Failed, denied, and degraded responses are intentionally not cached. |
| 24d | `app/service.py -> _audit()` and `app/audit.py -> write()` | Writes decision metadata, input hash, output hash, trace ID, and latency. | Audit is the accountability trail for gateway decisions. |
| 26-27 | `app/schemas.py -> GatewayResponse.to_dict()` and `main.py -> _send_json()` | Converts dataclasses to JSON and writes HTTP response. | The HTTP layer stays separate from gateway decisions. |
| 28 | `web/app.js -> renderResponse()` and `renderFlow()` | Shows status, route, provider, tokens, cost, trace ID, decision flow, and audit table. | The workbench makes the invisible control path visible. |

## The Main Method to Master

Read [GatewayService.handle()](app/service.py) in one sitting.

It has five control gates:

1. **Identity gate**: `resolve_identity(headers, request)`
2. **Pre-request policy gate**: `evaluate_pre_request(request, identity, config)`
3. **Route and budget gate**: `select_route(request)` plus `check_budget(...)`
4. **Cache gate**: `cache.key(...)` plus `cache.get(...)`
5. **Provider and post-response gate**: `_call_provider(...)` plus `evaluate_post_response(...)`

The provider call happens only after the first four gates pass.

## Scenario Walkthroughs

### Happy Path

Use the `happy` scenario in [web/app.js](web/app.js).

Flow:

```text
sendGatewayRequest()
  -> GatewayHandler.do_POST()
  -> GatewayRequest.from_dict()
  -> GatewayService.handle()
  -> resolve_identity()
  -> evaluate_pre_request()
  -> RoutePlanner.select_route()
  -> check_budget()
  -> ResponseCache.get()
  -> MockProvider.generate()
  -> evaluate_post_response()
  -> consume_budget()
  -> _response(status="completed")
  -> ResponseCache.set()
  -> _audit(action="completed")
  -> response.to_dict()
  -> renderResponse() + renderFlow()
```

Expected result:

- `status = completed`
- route is `standard`
- provider is `mock-primary`
- audit event is written
- cache may be written if `cache_mode = read_write`

Test to read:

- `test_cache_hit_avoids_second_provider_call()` starts with a successful first call.

### Policy Denial Path

Use either missing scope or blocked content.

Core code:

- [auth.py](app/auth.py): `resolve_identity()`
- [policy.py](app/policy.py): `evaluate_pre_request()`
- [service.py](app/service.py): early `_response()` and `_audit()`

Expected result:

- `status = policy_denied`
- provider is not called
- audit event is written
- decision flow shows where the request failed

Tests to read:

- `test_audit_event_is_emitted_for_policy_denial()`
- `test_disallowed_model_is_rejected()`

### Human Review Path

Use the `review` scenario in [web/app.js](web/app.js), which includes `medical diagnosis`.

Core code:

- [policy.py](app/policy.py): `config.review_terms`
- [policy.py](app/policy.py): `evaluate_pre_request()`
- [service.py](app/service.py): `if decision.review_required`

Expected result:

- `status = waiting_review`
- `review_required = true`
- reason code includes `human_review_required`
- provider is not called

Test to read:

- `test_high_risk_request_routes_to_review()`

### Budget Denial Path

Use the `budget` scenario in [web/app.js](web/app.js), which asks for a very large output.

Core code:

- [budget.py](app/budget.py): `estimate_request_tokens()`
- [budget.py](app/budget.py): `check_budget()`
- [service.py](app/service.py): `except (RoutingError, BudgetExceeded)`

Expected result:

- `status = policy_denied`
- reason code includes `budget_exhausted`
- provider is not called
- audit event is written

Test to read:

- `test_tenant_without_budget_is_blocked()`

### Model Allowlist Denial Path

Use the `model` scenario in [web/app.js](web/app.js).

Core code:

- [config.py](app/config.py): `tnt_restricted`
- [policy.py](app/policy.py): requested model allowlist check

Expected result:

- `status = policy_denied`
- reason code includes `model_not_allowed`
- route selection does not proceed

Test to read:

- `test_disallowed_model_is_rejected()`

### Provider Fallback Path

Use the `fallback` scenario in [web/app.js](web/app.js), which sends `simulate-provider-failure`.

Core code:

- [providers/mock.py](app/providers/mock.py): `fail_on`
- [service.py](app/service.py): `except ProviderError`
- [routing.py](app/routing.py): `fallback_route()`

Expected result:

- primary provider is called once and fails
- fallback provider is called once
- `status = degraded`
- route becomes `fallback`
- `degraded_reason = primary_provider_failed`

Test to read:

- `test_provider_failure_uses_fallback_when_degraded_allowed()`

### Cache Hit Path

Use the `cache` scenario in [web/app.js](web/app.js). It sends the same request twice.

Core code:

- [cache.py](app/cache.py): `key()`, `get()`, `set()`
- [service.py](app/service.py): cache hit branch

Expected result:

- first request calls provider and writes cache
- second request returns `cached = true`
- second request skips provider
- audit still records the cache-hit decision

Test to read:

- `test_cache_hit_avoids_second_provider_call()`

## How Data Moves Through the Code

Request data starts as browser form state:

```text
web/app.js -> payload()
```

It becomes JSON over HTTP:

```text
POST /v1/gateway/chat
```

It becomes typed Python objects:

```text
GatewayRequest
GatewayInput
GatewayOptions
```

It accumulates gateway decisions:

```text
Identity
PolicyDecision
Route
Usage
GatewayResponse
AuditEvent
```

It returns to the browser as JSON:

```text
GatewayResponse.to_dict()
```

Then the UI renders:

```text
renderResponse()
renderFlow()
renderAudit()
```

## What to Search For

Use these search terms while learning:

```text
Sequence 01
Sequence 05
Gate 1
Gate 2
policy_denied
waiting_review
degraded
completed_cache_hit
budget_exhausted
model_not_allowed
simulate-provider-failure
decision_flow
```

## Tests as Learning Material

Read the tests after reading the service flow.

| Test | Behavior It Proves |
| --- | --- |
| `test_tenant_without_budget_is_blocked` | Budget denial stops before provider invocation. |
| `test_disallowed_model_is_rejected` | Tenant model allowlist is enforced. |
| `test_high_risk_request_routes_to_review` | Human-review policy prevents provider calls. |
| `test_provider_failure_uses_fallback_when_degraded_allowed` | Provider failure can route to fallback. |
| `test_audit_event_is_emitted_for_policy_denial` | Denied requests still write audit events. |
| `test_cache_hit_avoids_second_provider_call` | Cache hit skips provider execution. |
| `test_chat_endpoint_returns_decision_flow_and_audit` | HTTP endpoint returns decision flow and writes audit. |

## Small Learning Exercises

Try these after you understand the happy path:

1. Add a new `review_terms` phrase in [config.py](app/config.py), then send a request containing that phrase.
2. Add a new blocked term in [config.py](app/config.py), then confirm the provider is not called.
3. Change `tnt_restricted` to allow `premium`, then inspect how the model denial behavior changes.
4. Temporarily set `allow_degraded` to `false` in the UI payload, then run the fallback scenario.
5. Add a new route in [config.py](app/config.py), then confirm `config_snapshot()` exposes it to the UI.
6. Read [app/providers/aws_bedrock.py](app/providers/aws_bedrock.py), then compare its `generate()` method with [app/providers/mock.py](app/providers/mock.py).
7. Read [app/providers/oci_generative_ai.py](app/providers/oci_generative_ai.py), then compare its `ChatDetails` object construction with the AWS `converse()` dictionary payload.

Run tests after each change:

```bash
python3 -m unittest discover -s examples/ai-gateway/tests
```

## What This MVP Does Not Implement

This example intentionally keeps infrastructure small. Production systems would add:

- real authentication and authorization
- durable audit storage
- distributed cache
- provider SDK integrations
- request rate limiting
- streaming responses
- richer PII and safety classifiers
- structured output validation
- metrics and tracing exporters
- idempotency storage
- tenant admin configuration APIs

For production considerations, read [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
