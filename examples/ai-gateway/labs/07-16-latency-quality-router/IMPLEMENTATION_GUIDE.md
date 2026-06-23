# Latency Quality Router Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Latency Quality Router example as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and run commands
- [Code Calling Sequence](../../../../docs/diagrams/latency-quality-router/code-calling-sequence.md) for the numbered runtime flow
- [LatencyQualityService.handle()](app/service.py) as the main code path
- [test_latency_quality.py](tests/test_latency_quality.py) as executable proof of behavior
- [test_cloud_providers.py](tests/test_cloud_providers.py) as executable proof of AWS/OCI request shapes

## How to Use This Guide

Do not read the files alphabetically. Read the request path first, then inspect the helper modules that support each gate.

Recommended setup:

1. Open this guide.
2. Open [docs/diagrams/latency-quality-router/code-calling-sequence.md](../../../../docs/diagrams/latency-quality-router/code-calling-sequence.md).
3. Open [app/service.py](app/service.py).
4. Search the code for `Sequence 01`, `Sequence 05`, `Gate 1`, `Gate 2`, and so on.
5. After each section, run or inspect the matching test in [tests/test_latency_quality.py](tests/test_latency_quality.py).

The comments in the code use this format:

```text
Sequence XX: maps code to the code-calling sequence diagram.
Purpose: explains why the method exists.
Gate N: marks an important router control decision.
```

## Mental Model

The router decides how much quality work fits inside a request's latency and risk constraints.

It does not blindly call the largest model. It first resolves identity, applies policy, chooses a task profile, allocates latency budget, selects a route, checks cache, optionally retrieves context, calls a provider, validates output, writes audit, and returns one structured response shape.

Main idea:

```text
Browser request
  -> HTTP adapter
  -> typed request
  -> identity and policy gate
  -> task profile gate
  -> latency budget gate
  -> route selection gate
  -> cache/context gate
  -> provider and validation gate
  -> audit event
  -> browser rendering
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [web/app.js](web/app.js) | Browser workbench controller | You want to see exact scenario payloads. |
| [app/main.py](app/main.py) | HTTP adapter | You want request parsing and response serialization. |
| [app/schemas.py](app/schemas.py) | Request/response contracts | You want to understand the typed data moving through the router. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/auth.py](app/auth.py) | Identity resolution | You want tenant, app, and scope checks. |
| [app/policy.py](app/policy.py) | Pre-request policy | You want data-class, risk, and review checks. |
| [app/profiles.py](app/profiles.py) | Task profile resolver | You want task-to-profile mapping. |
| [app/budget.py](app/budget.py) | Latency budget allocator | You want to see quality work reduced under tight budgets. |
| [app/routing.py](app/routing.py) | Route selection | You want model route and fallback decisions. |
| [app/cache.py](app/cache.py) | Response cache | You want tenant/app/profile/model/policy scoped cache keys. |
| [app/retrieval.py](app/retrieval.py) | Context retrieval | You want deterministic grounded-answer context. |
| [app/validation.py](app/validation.py) | Quality gate | You want citation and grounding validation. |
| [app/providers/mock.py](app/providers/mock.py) | Mock provider | You want timeout and route behavior without external calls. |
| [app/providers/aws_bedrock.py](app/providers/aws_bedrock.py) | Optional AWS Bedrock adapter | You want to see how the route contract maps to Bedrock Runtime `converse()`. |
| [app/providers/oci_generative_ai.py](app/providers/oci_generative_ai.py) | Optional OCI Generative AI adapter | You want to see how the route contract maps to OCI `chat()`. |
| [app/audit.py](app/audit.py) | Audit event sink | You want decision evidence. |
| [tests/test_latency_quality.py](tests/test_latency_quality.py) | Core behavior tests | You want executable architecture scenarios. |
| [tests/test_cloud_providers.py](tests/test_cloud_providers.py) | Cloud adapter tests | You want fake-client proof of AWS and OCI API payloads. |

## First Reading Pass

Read these methods in order:

1. [web/app.js](web/app.js): scenario payloads and `sendRequest()`
2. [app/main.py](app/main.py): `LatencyQualityHandler.do_POST()`
3. [app/schemas.py](app/schemas.py): `LatencyQualityRequest.from_dict()`
4. [app/service.py](app/service.py): `LatencyQualityService.handle()`
5. [app/service.py](app/service.py): `_response()` and `_audit()`
6. [app/providers/aws_bedrock.py](app/providers/aws_bedrock.py): `AwsBedrockLatencyProvider.generate()`
7. [app/providers/oci_generative_ai.py](app/providers/oci_generative_ai.py): `OciGenerativeAiLatencyProvider.generate()`
8. [web/app.js](web/app.js): `renderResult()` and `refreshAudit()`

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `web/app.js -> sendRequest()` | Builds headers and JSON body for `POST /v1/ai-routing/decide`. | Browser request is the external contract. |
| 02-03 | `main.py -> do_POST()` and `schemas.py -> from_dict()` | Converts raw JSON into typed request objects. | The service layer avoids untyped dictionaries. |
| 04 | `service.py -> handle()` | Main method; read top to bottom. | This is where the architecture becomes executable. |
| 05-06 | `auth.py -> resolve_identity()` | Bearer token, tenant header, app header, and scopes. | Identity must be trusted before route/cache/provider work. |
| 07-08 | `policy.py -> evaluate_pre_request()` | Tenant policy, quality tier, data class, review terms. | High-risk or disallowed requests stop before provider calls. |
| 09-10 | `profiles.py -> select_profile()` | Maps task/risk/quality to route profile. | The system chooses quality depth by task, not by model name. |
| 11-12 | `budget.py -> allocate_execution_depth()` | Reduces retrieval/reranking or queues async under tight budgets. | Latency budget changes execution depth. |
| 13-14 | `routing.py -> select_route()` | Chooses model route and handles unhealthy routes. | Provider/model selection is deterministic. |
| 15-16 | `cache.py -> key()` and `get()` | Scoped cache key uses tenant, app, profile, route, model, prompt, and policy. | Cache must not cross control boundaries. |
| 17 | `retrieval.py -> retrieve()` | Token-overlap context retrieval. | Grounded routes use supporting context. |
| 19-20 | `providers/mock.py -> generate()` | Deterministic provider output or timeout. | Tests prove fallback without real providers. |
| 19-20 | `providers/aws_bedrock.py -> generate()` | Builds a Bedrock Runtime `converse()` request and normalizes response fields. | Shows how route/model/context maps to AWS without changing service code. |
| 19-20 | `providers/oci_generative_ai.py -> generate()` | Builds OCI `ChatDetails` and `GenericChatRequest`, calls `chat()`, and normalizes response fields. | Shows how route/model/context maps to OCI without changing service code. |
| 21-22 | `validation.py -> validate_output()` | Citation and grounding rules. | Unsafe or unsupported output does not silently return. |
| 24 | `audit.py -> write()` | Writes hashes, route profile, model route, latency, and trace. | Audit proves why a route decision happened. |

## The Main Method to Master

Read [LatencyQualityService.handle()](app/service.py) in one sitting.

It has seven control gates:

1. **Identity and policy gate**: `resolve_identity()` and `evaluate_pre_request()`
2. **Task profile gate**: `TaskProfileResolver.select_profile()`
3. **Latency budget gate**: `allocate_execution_depth()`
4. **Route selection gate**: `RoutePlanner.select_route()`
5. **Cache and context gate**: `ResponseCache.get()` and `ContextStore.retrieve()`
6. **Provider and validation gate**: provider `generate()` and `validate_output()`
7. **Audit and telemetry gate**: `_audit()` and stable response observability

## Scenario Walkthroughs

### Fast Classification

Expected result:

- `status = completed`
- profile is `interactive_fast`
- route is `fast-small`
- retrieval is skipped

Test to read:

- `test_fast_classification_uses_interactive_fast_profile()`

### Grounded Answer

Expected result:

- `status = completed`
- profile is `grounded_quality`
- retrieval returns supporting context
- citations are required and validated

Test to read:

- `test_grounded_answer_uses_retrieval_and_citation_validation()`

### Tight Latency Budget

Expected result:

- `status = degraded`
- route is reduced to `fast-small`
- reason includes `retrieval_skipped_latency_budget`

Test to read:

- `test_tight_latency_budget_degrades_quality_depth()`

### Provider Timeout

Expected result:

- primary route times out
- fallback route serves the request
- response is `degraded`

Test to read:

- `test_provider_timeout_uses_fallback_when_degraded_allowed()`

### AWS Bedrock Adapter

Expected result:

- adapter calls `client.converse(...)`
- `ModelRoute.model` maps to Bedrock `modelId`
- request, context, latency budget, quality tier, and risk tier become Bedrock message text
- `max_tokens`, temperature, latency preference, and request metadata map to Bedrock request fields
- Bedrock usage and metrics become `ProviderResult`

Test to read:

- `test_aws_bedrock_provider_uses_converse_api_shape()`

### OCI Generative AI Adapter

Expected result:

- adapter calls `client.chat(chat_details, opc_request_id=...)`
- `ModelRoute.model` maps to `OnDemandServingMode(model_id=...)`
- request and context become `GenericChatRequest.messages`
- token limit, temperature, and metadata map to `GenericChatRequest`
- OCI usage becomes `ProviderResult`

Test to read:

- `test_oci_provider_uses_chat_api_shape()`

### Validation Failure

Expected result:

- provider returns text without citations
- validation fails with `missing_citations`
- response is `failed`

Test to read:

- `test_validation_failure_does_not_return_unsafe_output()`

## Learning Exercises

1. Add a new route profile for `batch_enrichment`.
2. Add a test that proves `batch_enrichment` routes to `async_queued` under low budgets.
3. Add another validation rule that blocks low-confidence grounded answers.
4. Extend the cache key with `schema_version`.
5. Add a provider-health test where `quality-large` is unhealthy and fallback is selected before the provider call.
6. Add a route policy entry for an AWS Bedrock optimized-latency route.
7. Add a route policy entry for an OCI on-demand route.
