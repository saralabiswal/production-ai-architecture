# Chapter 21: AI Gateway

The AI Gateway reference implementation is the first complete codebase to read because it shows the core production lifecycle in one request path. It is intentionally small. That is the point. The control sequence is visible without hiding behind infrastructure.

This chapter is a reading guide. The goal is not to memorize every helper. The goal is to see why the provider call happens late.

## The Naive Approach

The naive way to read the gateway is alphabetically.

Let us look at why that fails.

Figure 21-1. Alphabetical reading hides the request path.

```text
auth.py
budget.py
cache.py
config.py
service.py
```

As shown in Figure 21-1:

1. Helper files appear before the orchestration path.
2. The reader sees functions before seeing why they exist.
3. The provider adapter looks as important as policy.
4. The architecture sequence disappears.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Provider-first reading | High | The model adapter is easier to recognize than the control gates | Readers miss that identity, policy, routing, budget, and cache run first |
| Cache misunderstood | High | Cache is read as a performance helper | Tenant and policy cache boundaries are overlooked |
| Audit treated as logging | High | Audit appears as a utility file | Accountability evidence looks optional |
| Routing underweighted | Medium | Route selection looks like config mapping | Cost, latency, fallback, and model policy are missed |
| Tests read too late | Medium | Behavior tests are separate from code | Readers miss executable proof of each path |

The gateway should be read by request flow.

## Step 1: Start at the Boundary

Let us begin where the request enters.

Figure 21-2. The HTTP boundary produces a typed request.

```text
web/app.js
   |
   v
app/main.py
   |
   v
GatewayRequest
```

As shown in Figure 21-2:

1. The browser workbench sends headers and a JSON body.
2. The HTTP adapter parses the request.
3. The schema layer produces `GatewayRequest`.
4. The service receives typed data.

Read `web/app.js`, then `app/main.py`, then `app/schemas.py`.

## Step 2: Read `GatewayService.handle()`

Let us follow the main method top to bottom.

Figure 21-3. The gateway gates the provider call.

```text
Identity
   |
   v
Policy
   |
   v
Route + budget
   |
   v
Cache
   |
   v
Provider
   |
   v
Validation + audit
```

As shown in Figure 21-3:

1. Identity binds tenant, app, and scope.
2. Policy blocks or routes review before provider work.
3. Routing and budget decide whether the request can proceed.
4. Cache lookup is scoped by tenant, route, model, and policy.
5. Provider execution happens only after earlier gates pass.
6. Output policy, budget consumption, response shaping, cache write, and audit finish the path.

This method is the gateway architecture.

## Step 3: Read Tests as Scenario Documentation

Let us use tests to see behavior.

Figure 21-4. Tests prove terminal paths.

```text
test_gateway.py
      |
      +--> completed
      +--> policy_denied
      +--> waiting_review
      +--> fallback
      +--> cache_hit
```

As shown in Figure 21-4:

1. Each test names a production behavior.
2. Denials still return structured responses.
3. Cache hits avoid provider calls.
4. Fallback and review are visible terminal paths.

The tests are not just correctness checks. They are executable architecture notes.

## Production Runtime Flow

Let us walk through the reference implementation.

1. `web/app.js` builds a request.
2. `app/main.py` parses HTTP and creates `GatewayRequest`.
3. `GatewayService.handle()` creates a trace.
4. `auth.py` resolves identity.
5. `policy.py` evaluates pre-request policy.
6. `routing.py` selects a route.
7. `budget.py` estimates and checks tokens.
8. `cache.py` checks a scoped cache key.
9. `providers/mock.py` or a cloud adapter returns normalized output.
10. `policy.py` checks post-response output.
11. `budget.py` consumes actual usage.
12. `service.py` builds `GatewayResponse`.
13. `audit.py` records decision evidence.

That is the same lifecycle the earlier chapters described.

## Key Design Decision: Thin Wrapper or Control Plane

Option A: thin provider wrapper

Pros:
- Easy to build.
- Provider behavior is obvious.
- Product teams get model access quickly.

Cons:
- Policy, routing, budget, cache, fallback, and audit remain scattered.
- Provider migration affects applications.
- Incidents cannot be reconstructed consistently.

Option B: deterministic gateway control plane

Pros:
- Model access is governed.
- Provider choice is isolated.
- Responses have one contract.
- Audit and cost are standard.

Cons:
- Gateway reliability becomes shared infrastructure.
- Product teams must adopt the request contract.
- Platform team owns route and policy operations.

The reference implementation chooses Option B.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Gateway routes | fast, standard, premium, restricted |
| Provider adapters | mock plus cloud examples |
| Policy checks | scope, tenant, allowlist, blocked terms, review terms |
| Budget checks | preflight estimate, actual consumption |
| Cache key dimensions | tenant, app, route, model, policy, prompt |
| Audit event | one per terminal request |

The implementation is small, but the dimensions are production-shaped.

## The Decision We Almost Got Wrong

The tempting decision was to read provider adapters first.

It looked natural because AI systems feel model-centered. The failure is educational: the reader misses the fact that the provider is late and replaceable.

The non-obvious problem was that provider code teaches API syntax, not architecture.

Read `GatewayService.handle()` first. Then provider adapters make sense.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: HTTP boundary, typed request/response,         |
|             identity, policy, route, budget, cache,        |
|             provider adapter, audit                        |
| Defer this: Full provider marketplace and route optimizer  |
| Skip this: App teams calling provider APIs directly        |
| Risk accepted: Early routes are conservative               |
+------------------------------------------------------------+
```

The reference gateway is the book's first platform control plane.

## Reference Code

Start with `examples/ai-gateway/app/service.py`. Use `examples/ai-gateway/IMPLEMENTATION_GUIDE.md` and `examples/ai-gateway/tests/test_gateway.py` as the reading map and executable proof.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-21`.

## Wrap Up

After this chapter, the system can:

- read the gateway implementation by request flow
- identify every deterministic gate before provider invocation
- connect cache, fallback, budget, and audit to production behavior
- use tests as architecture documentation

It still cannot:

- walk through retrieval, citations, and evidence handling in the RAG implementation

That is the job of the next chapter.

Design principle:

In a gateway, the provider call is late because governance comes first.
