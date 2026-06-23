# Chapter 14: Caching and Capacity Planning

A SaaS company enables semantic caching for its AI support assistant. Latency drops. Provider bills fall. Then a customer sees an answer generated from another tenant's policy wording because the cache key ignored tenant configuration. The response was fast. It was a data isolation incident.

Caching is not only a performance optimization. In AI systems, cache reuse is a policy decision.

Capacity planning has the same problem. Counting requests is not enough. AI systems bottleneck on tokens, latency-driven concurrency, provider quota, region limits, and fallback traffic.

## The Naive Approach

The naive design adds a cache and scales replicas when traffic rises.

Let us look at it.

Figure 14-1. The naive platform caches prompts and counts requests.

```text
Request
   |
   v
Prompt cache
   |
   v
Model provider
   |
   v
Scale by RPS
```

As shown in Figure 14-1:

1. Similar requests reuse cached responses.
2. Cache keys focus on prompt text.
3. Capacity planning uses requests per second.
4. Provider quota is checked late.

This improves early performance. It can also break tenant isolation and miss the real bottleneck.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Cross-tenant cache reuse | Critical | Cache key omits tenant, app, policy, or model | One tenant can receive another tenant's answer |
| Stale policy reuse | Critical | Policy version is not part of cache identity | Disallowed answers keep serving after policy changes |
| Sensitive data cached | High | Cache policy ignores data classification | Regulated or private content persists in reusable storage |
| Token bottleneck missed | High | Capacity is planned by RPS only | Provider quota fails under large prompts or outputs |
| In-flight concurrency missed | Medium | Latency is not included in planning | Gateway replicas or provider connections saturate |
| No invalidation path | Medium | Cache entries cannot be purged by tag | Incidents require broad cache flushes or downtime |

The naive design treats cache and capacity as generic web problems. AI systems need stricter boundaries.

## Step 1: Make Cache Policy Explicit

Let us put policy before cache lookup.

Figure 14-2. Cache reuse happens only inside the same control context.

```text
Request
   |
   v
Cache policy
   |
   v
Key: tenant + app + model + policy + prompt hash
   |
   v
Hit, miss, or bypass
```

As shown in Figure 14-2:

1. Cache policy decides whether reads and writes are allowed.
2. Sensitive or no-cache requests bypass the cache.
3. The key includes tenant, app, model, route, policy version, schema version, and prompt fingerprint.
4. Audit records hits, misses, bypasses, and invalidations.

Semantic cache is riskier than exact cache. It should start disabled for high-risk workflows.

## Step 2: Plan Capacity by Tokens and Concurrency

Let us size model-serving demand correctly.

Figure 14-3. Capacity planning considers tokens, latency, quota, and replicas.

```text
Workload forecast
       |
       v
Tokens per minute
       |
       v
In-flight concurrency
       |
       v
Provider quota + gateway replicas
```

As shown in Figure 14-3:

1. Forecasts include requests, input tokens, output tokens, peak multiplier, and headroom.
2. Token demand is compared with provider quotas.
3. Latency determines in-flight concurrency.
4. Gateway replica count is checked against concurrent work.

A system with fewer requests and larger prompts may need more provider quota than a high-RPS classifier.

## Step 3: Connect Cache to Capacity Planning

Let us use cache behavior as a capacity input.

Figure 14-4. Cache hit rate changes provider demand.

```text
Traffic forecast
      |
      v
Cache eligibility and hit rate
      |
      v
Provider token demand
      |
      v
Capacity recommendation
```

As shown in Figure 14-4:

1. Eligible cache traffic reduces provider token demand.
2. Cache bypass traffic still needs full capacity.
3. Invalidation events can cause demand spikes.
4. Capacity plans include headroom for cache misses and provider fallback.

Caching reduces load only when it is safe and predictable.

## Production Runtime Flow

Let us walk through cached serving and planning.

1. The request enters with tenant, app, route, model, policy version, and cache mode.
2. Cache policy checks sensitivity, freshness, route, and tenant rules.
3. Exact cache lookup runs inside the full control context.
4. Optional semantic cache runs only for approved low-risk routes.
5. Misses and bypasses call the provider.
6. Eligible responses are stored with TTL and invalidation tags.
7. Audit records the cache decision and response source.
8. Capacity planning uses traffic forecasts, token sizes, latency, headroom, cache hit rate, and provider quota.
9. The plan recommends ready, scale gateway, or request provider quota.

The cache is part of governance. The capacity plan is part of reliability.

## Key Design Decision: Cache for Speed or Cache by Policy

Option A: cache for speed

Pros:
- Reduces latency quickly.
- Lowers provider cost.
- Easy to measure hit rate.

Cons:
- Can leak across tenants or policies.
- Stale answers survive policy changes.
- Sensitive data may persist in cache.
- Semantic matches can return wrong context.

Option B: cache by policy

Pros:
- Reuse stays inside tenant, model, route, and policy boundaries.
- Sensitive workflows can bypass cache.
- Invalidation is targeted.
- Audit can explain cache decisions.

Cons:
- Lower hit rate.
- More key design and metadata required.
- Cache policy must evolve with routes.

Production AI systems should cache by policy. Speed is useful only when reuse is safe.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Peak traffic | 180 requests per second |
| Average tokens | 2,000 input, 700 output |
| Model latency | 2.5 seconds p95 |
| Eligible cache traffic | 35 percent |
| Expected hit rate | 20 percent overall |
| Provider demand reduction | about 20 percent of eligible token volume |
| Headroom | 30 percent for invalidations and fallback |
| Provider quota check | tokens per minute by model and region |

The cache helps. It does not eliminate capacity planning. A policy invalidation can turn yesterday's cache hits into today's provider spike.

## The Decision We Almost Got Wrong

The tempting decision was to key the cache by normalized prompt text.

It looked correct because identical prompts returned identical answers. The failure appeared when two tenants used the same prompt with different policy documents. The key matched. The answer did not belong to both tenants.

The non-obvious problem was that prompt identity is not control identity.

We changed the cache key to include tenant, app, model, route, policy version, schema version, and prompt hash.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Exact cache with policy-aware keys, TTL,       |
|             bypass rules, invalidation tags, capacity      |
|             calculator for tokens and concurrency          |
| Defer this: Semantic cache and automatic demand forecasting|
| Skip this: Cross-tenant or prompt-only cache reuse         |
| Risk accepted: Conservative cache eligibility lowers hit   |
|             rate until safety tests mature                 |
+------------------------------------------------------------+
```

The minimum viable version trades hit rate for safety.

## Reference Code

Start with `examples/ai-gateway/labs/07-17-llm-caching-strategies/app/service.py` for cache policy and keys. Then read `examples/ai-gateway/labs/07-26-ai-capacity-planning/app/service.py` and `examples/ai-gateway/labs/07-18-rate-limiting-cost-management/app/service.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-14`.

## Wrap Up

After this chapter, the system can:

- reuse responses only inside safe policy boundaries
- invalidate cache entries by tenant, policy, model, route, or template
- plan capacity by token demand and in-flight concurrency
- include cache behavior in provider quota planning

It still cannot:

- survive provider and dependency failures with explicit degraded behavior
- route across regions under residency constraints

Those are the jobs of the next two chapters.

Design principle:

Cache reuse is allowed only when the control context matches.
