# Chapter 13: Latency, Quality, and Cost

A media company adds AI recommendations to its home page and a support assistant to its help center. Both use the same high-quality model route. Support answers improve. The home page slows down. The recommendation system misses its 200 ms budget and users bounce before the model returns.

The platform did not choose a bad model. It failed to treat latency, quality, and cost as route-specific tradeoffs.

Every AI request should ask for an outcome under constraints. The system should choose how much model, retrieval, validation, and fallback work fits the task.

## The Naive Approach

The naive design uses one best model for every request.

Let us look at the path.

Figure 13-1. One model route serves every task.

```text
AI request
   |
   v
Same route
   |
   v
Large model
   |
   v
Response
```

As shown in Figure 13-1:

1. All tasks use the same model route.
2. Latency and cost are consequences, not inputs.
3. Retrieval and validation depth are fixed.
4. Fallback behavior is generic.

This is simple. It fails because tasks have different budgets and risk.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| High-risk under-validation | Critical | Fast paths are reused for regulated work | Unsafe or unsupported results can leave the system |
| Cost exposure | High | Low-value tasks use expensive routes | Spend grows without product or tenant attribution |
| Latency misses | High | Interactive tasks wait for deep model work | Users abandon product surfaces |
| Capacity starvation | High | Simple tasks consume scarce model capacity | Important workflows queue behind cheap work |
| Accidental fallback | Medium | Degradation is not route-specific | Systems return weak results where review was required |
| Poor evaluation | Medium | Quality is not measured by route | Teams optimize cost without seeing quality loss |

The naive design is good for one task. Production has many task classes.

The first control is the route profile.

## Step 1: Define Route Profiles

Let us map tasks to routes.

Figure 13-2. Route profiles encode latency, quality, and risk.

```text
Task type + risk tier
        |
        v
Route profile
        |
        +--> fast
        +--> standard
        +--> grounded
        +--> regulated
```

As shown in Figure 13-2:

1. The request names task type and risk tier.
2. Route profiles define latency target, model tier, retrieval depth, validation depth, and fallback.
3. The router selects an execution path before provider work.
4. Audit records the route decision.

Autocomplete and recommendations need fast routes. Support answers need standard or grounded routes. Regulated decisions need validation, review, or async handling.

## Step 2: Reserve Budget Before Provider Work

Let us make cost a gate, not a report.

Figure 13-3. Budget runs before the expensive call.

```text
Route decision
      |
      v
Token estimate
      |
      v
Budget reservation
      |
      v
Provider call or denial
```

As shown in Figure 13-3:

1. The system estimates input and output tokens.
2. Tenant or workflow budget is checked.
3. Capacity is reserved before provider work.
4. Actual usage reconciles after the response.

Budget denial is a controlled outcome. It should not be discovered after the provider has already charged the platform.

## Step 3: Evaluate Quality by Route

Let us connect route decisions to evaluation.

Figure 13-4. Each route has its own quality and cost signals.

```text
Route result
    |
    +--> latency
    +--> token cost
    +--> validation result
    +--> evaluation sample
```

As shown in Figure 13-4:

1. Latency is measured by route.
2. Cost is attributed by tenant, app, workflow, model, and route.
3. Evaluation checks whether cheaper or faster routes still meet quality requirements.
4. Route changes are tested before rollout.

The platform can now make tradeoffs intentionally.

## Production Runtime Flow

Let us walk through a routed request.

1. The request enters with tenant, task type, risk tier, quality tier, and latency budget.
2. Policy validates allowed routes and model tiers.
3. The route planner selects model, retrieval depth, timeout, cache, fallback, and validation depth.
4. Budget estimates token usage and reserves capacity.
5. Cache or fallback may satisfy low-risk requests.
6. The provider executes within the timeout budget.
7. Validation checks the result based on route requirements.
8. Cost ledger reconciles actual usage.
9. Audit and evaluation record route, latency, cost, quality, and fallback state.

The same platform can serve fast recommendations and deeper support answers because the route expresses the tradeoff.

## Key Design Decision: One Premium Path or Route Profiles

Option A: one premium path

Pros:
- Simple to implement.
- Quality is high for many tasks.
- Product teams do not choose routes.

Cons:
- Slow tasks and fast tasks compete.
- Low-value requests consume expensive capacity.
- High-risk tasks may still lack domain validation.
- Cost optimization becomes reactive.

Option B: route profiles by task and risk

Pros:
- Latency, quality, and cost are explicit.
- Review and fallback rules match risk.
- Capacity is easier to plan.
- Evaluation can compare routes.

Cons:
- Requires route configuration and governance.
- Product teams must classify tasks correctly.
- More observability is required.

Production platforms need route profiles. One premium path is not a strategy.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Fast route | 300 ms p95, low-cost model or deterministic ranker |
| Standard route | 3 seconds p95, standard model |
| Grounded route | 6 seconds p95, retrieval plus citations |
| Regulated route | async or review |
| Peak requests | 200 per second across all routes |
| Large-model cost reduction target | 25 percent through routing |
| Evaluation sample | 1 percent fast, 3 percent standard, 10 percent regulated |

The route table is a cost-control system and a quality-control system. Treat it like one.

## The Decision We Almost Got Wrong

The tempting decision was to make the large model the default route.

It looked correct because the answers were better in manual tests. The failure appeared on interactive surfaces. Users needed a response in hundreds of milliseconds, not seconds.

The non-obvious problem was that answer quality is only one dimension of product quality.

We changed the design by assigning route profiles per task and measuring quality, latency, and cost together.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Route profiles, latency budgets, token cost    |
|             estimates, budget reservation, route-level     |
|             audit and evaluation samples                   |
| Defer this: Dynamic route optimization and advanced        |
|             provider benchmarking                          |
| Skip this: One large-model route for every workflow        |
| Risk accepted: Initial route thresholds are conservative   |
+------------------------------------------------------------+
```

The minimum viable version makes tradeoffs explicit.

## Reference Code

Start with `examples/ai-gateway/labs/07-16-latency-quality-router/app/service.py` and `examples/ai-gateway/labs/07-18-rate-limiting-cost-management/app/service.py`. Then read `examples/ai-gateway/labs/07-26-ai-capacity-planning/app/service.py` and `examples/ai-gateway/labs/07-06-real-time-recommendation/app/service.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-13`.

## Wrap Up

After this chapter, the system can:

- route requests by task, risk, latency, quality, and cost
- reserve budget before provider work
- evaluate quality by route profile
- explain why different AI surfaces need different execution paths

It still cannot:

- decide which responses are safe to cache
- forecast capacity and provider quota deeply enough for growth

That is the job of the next chapter.

Design principle:

Latency, quality, and cost are route decisions, not after-the-fact metrics.
