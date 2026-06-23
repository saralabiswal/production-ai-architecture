# Chapter 15: Failover, Fallback, and Graceful Degradation

A travel company relies on an AI assistant to summarize itinerary changes. One provider has a regional outage. The assistant times out for every customer. An engineer adds a quick fallback to a smaller model. It works for simple summaries. It also answers a visa-policy question without citations. Legal disables the feature.

Fallback was available. It was not governed.

Graceful degradation is a product state. It must be planned, policy-controlled, visible to callers, and audited.

## The Naive Approach

The naive design retries and then uses any available model.

Let us look at it.

Figure 15-1. The naive fallback path treats any response as better than none.

```text
Request
   |
   v
Primary model
   |
   v
Retry
   |
   v
Fallback model
```

As shown in Figure 15-1:

1. The system calls the primary provider.
2. Failures trigger retries.
3. A fallback model is used when retry fails.
4. The response may not reveal degradation.

This improves uptime. It can also produce unsafe output.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Unsafe degraded output | Critical | Fallback ignores risk and data class | High-impact workflows receive weak or unsupported answers |
| Residency or model-policy violation | Critical | Fallback route is not checked against policy | Data can move to an unapproved provider or region |
| Retry storm | High | Failed providers keep receiving traffic | Outages worsen and latency spikes across tenants |
| Hidden degradation | High | Callers cannot see the response source | Users trust stale cache or template output as fresh model output |
| Duplicate review tickets | Medium | Fallback review path lacks idempotency | Human queues receive duplicate work |
| Poor incident audit | Medium | Provider attempts are not recorded | Operations cannot reconstruct failover behavior |

The naive fallback path optimizes availability alone. Production needs availability with policy.

## Step 1: Add Provider Health and Circuit Breaking

Let us avoid calling known-bad routes.

Figure 15-2. Health checks and circuits protect provider routes.

```text
Route decision
      |
      v
Provider health
      |
      +--> healthy -> call
      +--> unhealthy -> fallback policy
```

As shown in Figure 15-2:

1. Provider health is checked before calls.
2. Repeated failures open a circuit.
3. Unhealthy routes are skipped until recovery conditions pass.
4. Audit records each provider attempt and skip reason.

Failover should reduce load on a failed provider, not amplify it.

## Step 2: Make Degradation Policy-Aware

Let us decide what fallback is allowed.

Figure 15-3. Degradation depends on request risk.

```text
Primary unavailable
        |
        v
Degradation policy
        |
        +--> cache
        +--> template
        +--> human review
        +--> unavailable
```

As shown in Figure 15-3:

1. Low-risk requests may use cache or templates.
2. High-risk requests route to review or fail closed.
3. Freshness requirements decide whether cache is allowed.
4. The response source is visible to callers.

Graceful degradation is not pretending nothing happened. It is returning the best approved state.

## Step 3: Audit and Expose Fallback State

Let us make degraded behavior observable.

Figure 15-4. The response names source and status.

```text
Fallback result
      |
      v
Typed response
      |
      +--> completed
      +--> degraded
      +--> queued
      +--> unavailable
```

As shown in Figure 15-4:

1. The response tells the caller whether it is degraded.
2. Audit records provider attempts and fallback reasons.
3. Metrics track fallback rate, circuit state, and review queue growth.
4. Evaluation samples degraded output separately.

Users and systems must know when the answer came from cache, template, fallback model, review, or no source.

## Production Runtime Flow

Let us walk through an outage-safe request.

1. The request enters with task type, risk tier, data class, and degradation preference.
2. Route policy selects the primary provider and allowed fallback routes.
3. Provider health skips unhealthy routes.
4. The primary provider succeeds, fails, or times out.
5. Retry runs only within the retry budget.
6. Degradation policy selects cache, fallback provider, template, review, or unavailable.
7. The fallback route is checked against tenant, data residency, and model allowlists.
8. The response returns with source and status.
9. Audit records all attempts, skipped routes, fallback decision, latency, and reason codes.

Fallback is now a controlled branch, not an exception handler.

## Key Design Decision: Always Degrade or Fail Closed by Policy

Option A: always degrade

Pros:
- Higher apparent availability.
- Fewer hard failures.
- Better demo experience during provider issues.

Cons:
- Weak output can reach high-risk workflows.
- Users may not know an answer is stale or lower quality.
- Policy and residency can be bypassed under pressure.

Option B: fail closed or degrade by policy

Pros:
- High-risk workflows remain safe.
- Degraded output is visible and auditable.
- Fallback choices respect tenant, data, and route rules.
- Incident behavior is predictable.

Cons:
- Some users see unavailable or review states.
- More product design is required.
- Operations must monitor fallback and review queues.

Production systems should degrade by policy. Availability without safety is not reliability.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Primary provider error budget | 99.9 percent monthly |
| Fallback provider capacity | 50 percent of normal primary volume |
| Cache-eligible traffic | 25 percent |
| Review route during outage | 8 percent of high-risk requests |
| Retry budget | one retry before fallback |
| Circuit open threshold | 5 failures in 60 seconds per route |
| Degraded response target | visible in 100 percent of API responses |

Outage math matters. A fallback provider that can handle half the traffic must be protected by routing and degradation policy.

## The Decision We Almost Got Wrong

The tempting decision was to use a cached answer whenever the model was down.

It looked correct because users got a response. The failure appeared for freshness-sensitive policy questions. The cache was valid yesterday. It was unsafe today.

The non-obvious problem was that cache fallback needs the same freshness policy as normal retrieval.

We changed the design by making cache fallback route-specific and freshness-aware.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Provider health, circuit breaker, retry budget,|
|             fallback route table, degradation policy,      |
|             visible response source, fallback audit        |
| Defer this: Automated regional evacuation and advanced     |
|             provider cost optimization                     |
| Skip this: Silent fallback for regulated or high-risk      |
|             workflows                                      |
| Risk accepted: Some requests return unavailable instead of |
|             unsafe degraded output                         |
+------------------------------------------------------------+
```

The minimum viable version makes degraded behavior explicit.

## Reference Code

Start with `examples/ai-gateway/labs/07-19-failover-fallback/app/service.py` and `examples/ai-gateway/labs/07-21-graceful-degradation/app/service.py`. Then read `examples/ai-gateway/labs/07-20-high-availability-fault-tolerance/app/service.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-15`.

## Wrap Up

After this chapter, the system can:

- route around unhealthy providers with circuit breakers
- degrade only when policy allows it
- expose response source and degraded status
- audit every provider attempt and fallback decision

It still cannot:

- enforce regional residency and replication freshness across regions
- survive full regional failure with correct data placement

That is the job of the next chapter.

Design principle:

Degraded output is a product state, not a hidden failure mode.
