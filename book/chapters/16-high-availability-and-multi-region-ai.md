# Chapter 16: High Availability and Multi-Region AI

A healthcare platform runs its AI intake assistant in two regions. During a regional outage, traffic fails over successfully. Then the privacy team discovers that EU patient data was served from a US region because latency routing picked the fastest healthy endpoint. The outage was handled. Residency was not.

The fastest region is not always the allowed region.

High availability for AI systems must combine health, failover, dependency criticality, replication freshness, and data residency. Availability cannot bypass governance.

## The Naive Approach

The naive design routes to the nearest healthy region.

Let us look at it.

Figure 16-1. The naive multi-region router optimizes latency and health.

```text
Request
   |
   v
Nearest healthy region
   |
   v
Regional model provider
   |
   v
Response
```

As shown in Figure 16-1:

1. The router checks regional health.
2. It chooses the lowest-latency healthy region.
3. The regional provider handles the request.
4. Residency, replication lag, and critical dependencies are secondary checks.

This improves availability. It can violate data policy.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Residency violation | Critical | Latency routing runs before data policy | Restricted data can be processed in an unapproved region |
| Governance bypass during outage | Critical | Failover ignores classification and tenant rules | Availability response becomes a compliance incident |
| Stale regional state | High | Replication lag is not checked | Policy, cache, or idempotency state can be outdated |
| Critical dependency bypass | High | Identity or policy outages are treated as optional | Requests serve without required authorization |
| Duplicate side effects | Medium | Idempotency state is not replicated correctly | Cross-region retries repeat provider calls or tool actions |
| Weak recovery audit | Medium | Region and failover reasons are not recorded | Incident review cannot explain traffic movement |

The naive router solves location. Production routing must solve eligibility first.

## Step 1: Separate Critical and Noncritical Dependencies

Let us classify dependencies before serving.

Figure 16-2. Critical dependencies fail closed.

```text
Request
   |
   v
Critical dependency gate
   |
   +--> identity
   +--> policy
   +--> authorization
   |
   v
Serve, degrade, or unavailable
```

As shown in Figure 16-2:

1. Identity, policy, and authorization are critical.
2. If a critical dependency is unavailable, high-risk requests fail closed.
3. Noncritical dependencies can degrade.
4. Audit records dependency state.

Availability should not mean serving without policy.

## Step 2: Filter Regions by Residency and Freshness

Let us order the routing filters correctly.

Figure 16-3. Residency and freshness filter regions before latency.

```text
Candidate regions
       |
       v
Residency policy
       |
       v
Health filter
       |
       v
Replication lag filter
       |
       v
Latency selection
```

As shown in Figure 16-3:

1. Residency policy removes disallowed regions first.
2. Health removes unavailable regions.
3. Replication lag removes stale regions.
4. Latency chooses among eligible regions only.

This order matters. Latency is a tie-breaker after governance, not before it.

## Step 3: Preserve Idempotency and Audit Across Regions

Let us make failover replay-safe.

Figure 16-4. Cross-region state must preserve terminal decisions.

```text
Regional request
      |
      v
Replicated idempotency state
      |
      v
Regional provider call
      |
      v
Audit stream and reconciliation
```

As shown in Figure 16-4:

1. Idempotency state prevents duplicate provider work after failover.
2. Audit records selected region and failover reason codes.
3. Replication lag is measured and enforced.
4. Recovery reconciles audit streams after incidents.

Failover is useful only if it does not duplicate work or lose evidence.

## Production Runtime Flow

Let us walk through a multi-region AI request.

1. The request enters with tenant, user region, data classification, and idempotency key.
2. Critical dependency health is checked for identity, policy, and authorization.
3. Residency policy filters allowed serving regions.
4. Region health removes unhealthy regions.
5. Replication lag removes regions with stale policy, cache, idempotency, or audit state.
6. The router chooses the lowest-latency eligible region.
7. The regional gateway calls the approved provider route.
8. Failover occurs only if another eligible region exists and cross-region processing is allowed.
9. Audit records selected region, filtered regions, failover state, and reason codes.
10. The response returns completed, failed-over, degraded, unavailable, or policy denied.

The system is available only inside the boundaries policy allows.

## Key Design Decision: Latency-First or Residency-First Routing

Option A: latency-first routing

Pros:
- Fastest average response time.
- Simple global load balancing.
- Easy to reason about for public workloads.

Cons:
- Can violate tenant and data residency policy.
- Stale replicated state may serve requests.
- Failover may bypass governance during incidents.

Option B: residency-first routing with health and freshness filters

Pros:
- Data policy is enforced before routing.
- Failover remains compliant.
- Stale regions are removed before serving.
- Audit can explain every regional decision.

Cons:
- Some users receive higher latency.
- Some outages return unavailable instead of cross-region failover.
- Requires region topology and replication monitoring.

For regulated AI, Option B is mandatory. Availability cannot be measured separately from compliance.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Serving regions | 4 regions across US, EU, and APAC |
| Residency groups | US-only, EU-only, global-low-risk |
| Provider routes | primary and fallback per region |
| Replication lag limit | under 5 seconds for idempotency and policy |
| Regional health check | every 10 seconds |
| Failover target | under 60 seconds for eligible traffic |
| Unavailable policy | fail closed for restricted data when no eligible region remains |

The availability target depends on data class. Global low-risk traffic can fail over broadly. Restricted healthcare data may not.

## The Decision We Almost Got Wrong

The tempting decision was to use the global load balancer's nearest-region policy.

It looked correct because it improved latency and handled regional outages. The failure appeared during a privacy review. The load balancer had no understanding of tenant residency rules or data classification.

The non-obvious problem was that network routing and data-governance routing are different decisions.

We changed the design by making residency the first filter, then health, then replication freshness, then latency.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Region topology, residency policy, health      |
|             checks, replication-lag checks, idempotency    |
|             replication, regional audit reason codes       |
| Defer this: Automated global evacuation and active-active  |
|             optimization for every workload                |
| Skip this: Latency-first routing for restricted data       |
| Risk accepted: Some requests return unavailable when no    |
|             compliant region is healthy                    |
+------------------------------------------------------------+
```

The minimum viable version protects residency before optimizing latency.

## Reference Code

Start with `examples/ai-gateway/labs/07-22-multi-region-ai-deployment/app/service.py`. Then compare `examples/ai-gateway/labs/07-20-high-availability-fault-tolerance/app/service.py` and `examples/agent-workflow/labs/07-30-cloud-anomaly-detection/app/service.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-16`.

## Wrap Up

After this chapter, the system can:

- distinguish critical dependencies from degradable dependencies
- filter regions by residency before latency
- enforce replication freshness before serving
- audit failover and regional routing decisions

It still cannot:

- build the governance and regulated-AI workflows that decide when humans must own final authority
- design review, fairness, appeal, and continuous assurance deeply enough

Those are the jobs of Part V.

Design principle:

Residency and freshness decide which regions are eligible. Latency chooses only among those regions.
