# 7.6 Design a Real-time AI Recommendation System

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | 7.6 |
| Area | AI System Design |
| Difficulty | Medium |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

A real-time AI recommendation system chooses the next best items for a user while a product page, feed, search surface, or media experience is loading.

The production challenge is not only ranking. A reliable recommendation service must read online user and session features, retrieve a bounded candidate set, enforce hard eligibility rules, rank eligible items, add diversity and business constraints, fall back when latency is too tight, and write serving evidence for experiments and audit.

Core principle:

> Recommendation is a serving control plane around a ranking model. The model scores candidates, but the system owns latency, eligibility, fallback, experimentation, and observability.

## Problem Definition

The system must return personalized recommendations for interactive product surfaces under a strict latency budget.

The design must handle:

- precomputed online features for users, items, sessions, and context
- candidate retrieval from multiple sources
- hard filters for blocked, expired, already-consumed, age-restricted, or region-restricted items
- model-backed or deterministic ranking
- fallback recommendations when personalization cannot finish
- experiment assignment and model version tracking
- impression, click, hide, report, purchase, and dwell-time feedback
- audit evidence for what was shown and why
- protection against runaway latency and unavailable model dependencies

## Core Requirements

### Functional Requirements

- Accept recommendation requests with tenant, user, surface, request ID, idempotency key, context, limit, and latency budget.
- Resolve online user features before candidate retrieval and ranking.
- Retrieve a bounded candidate set from one or more candidate sources.
- Filter ineligible candidates before ranking.
- Rank eligible candidates and return explainable reason codes.
- Return a safe fallback list when the latency budget is too small or no candidates remain.
- Avoid duplicate audit writes when a request is replayed with the same idempotency key.
- Record served item IDs, reason codes, latency budget, model or ranker version, and trace ID.
- Support experimentation through stable bucket assignment and model or policy versions.

### Non-Functional Requirements

- Keep recommendation serving inside the page or feed latency objective.
- Keep expensive feature computation out of the synchronous request path.
- Keep policy filters outside the ranker model.
- Make fallback behavior explicit and observable.
- Ensure tenant, user, and surface boundaries are enforced before retrieval.
- Support low-cardinality metrics by surface, model version, fallback reason, and experiment bucket.
- Keep feedback event ingestion decoupled from request serving.
- Avoid logging sensitive user features unnecessarily.

## Logical Architecture

[Logical architecture diagram](../diagrams/real-time-recommendation/logical.md)

```text
Product surface
  -> Recommendation service
  -> Idempotency check
  -> Request policy
  -> Latency budget check
  -> Online feature lookup
  -> Candidate retrieval
  -> Eligibility filters
  -> Ranker
  -> Fallback if needed
  -> Serving audit
  -> Stable response
```

The serving path should be bounded. It should not scan the full catalog, recompute long user histories, or run unbounded model work during page load.

## Technical Architecture

[Physical architecture diagram](../diagrams/real-time-recommendation/physical.md)

| Component | Responsibility |
| --- | --- |
| Product Surface | Calls the service for a page, feed, search, or watch-next slot |
| Recommendation API | Validates request shape, tenant, surface, idempotency, and latency budget |
| Online Feature Store | Serves precomputed user, item, session, and context features |
| Candidate Service | Retrieves a small candidate set from collaborative, content, popular, editorial, or sponsored sources |
| Eligibility Policy | Removes blocked, already-consumed, expired, age-restricted, and region-restricted items |
| Ranker | Scores eligible candidates using deterministic rules or a model-backed ranker |
| Post-Ranker Constraints | Adds diversity, freshness, deduplication, frequency caps, and business constraints |
| Fallback Store | Provides popular, editorial, or cached recommendations when personalization cannot complete |
| Audit Store | Records served item IDs, reason codes, ranker version, feature version, and trace ID |
| Event Stream | Captures impressions, clicks, hides, reports, purchases, and dwell-time feedback |
| Training Pipeline | Uses feedback and labels to update features, candidate generators, and ranking models |

## Runtime Flow

[Runtime sequence diagram](../diagrams/real-time-recommendation/runtime-sequence.md)

1. Client requests recommendations for a user, surface, context, and limit.
2. Service checks whether the idempotency key already has a stored response.
3. Request policy validates user ID, supported surface, limit, and latency budget.
4. If the latency budget is too small, the service returns a popular fallback list.
5. Service reads online user features.
6. Service retrieves candidate items for the surface.
7. Eligibility policy removes blocked, recent, and age-restricted items.
8. If no eligible candidates remain, the service returns fallback recommendations.
9. Ranker scores eligible candidates and returns the top results.
10. Service writes a serving audit event.
11. Service stores the idempotent response.
12. Client receives a stable response with item IDs, scores, reason codes, and audit ID.

## Data Model

### Recommendation Request

```json
{
  "request_id": "req_123",
  "user_id": "usr_1",
  "surface": "watch-next",
  "idempotency_key": "idem_123",
  "context": {
    "locale": "en-US",
    "device": "web"
  },
  "limit": 3,
  "latency_budget_ms": 80
}
```

### User Features

```json
{
  "user_id": "usr_1",
  "interests": ["rag", "search"],
  "recent_item_ids": ["vid_ai_gateway"],
  "blocked_item_ids": ["vid_blocked"],
  "age": 29,
  "feature_version": "features-v1"
}
```

### Ranked Recommendation

```json
{
  "item_id": "vid_rag",
  "score": 0.86,
  "reason_codes": ["interest_match"],
  "score_components": {
    "popularity": 0.32,
    "freshness": 0.18,
    "interest_overlap": 0.36
  }
}
```

### Recommendation Response

```json
{
  "request_id": "req_123",
  "status": "served",
  "recommendations": [
    {
      "item_id": "vid_rag",
      "score": 0.86,
      "reason_codes": ["interest_match"]
    }
  ],
  "reason_codes": ["filtered_recent_item"],
  "audit_event_id": "audit_1",
  "replayed": false
}
```

## API and Event Contracts

### Synchronous Serving API

```http
POST /v1/recommendations
Authorization: Bearer <token>
Idempotency-Key: idem_123
Content-Type: application/json
```

```json
{
  "user_id": "usr_1",
  "surface": "home",
  "limit": 5,
  "latency_budget_ms": 100,
  "context": {
    "locale": "en-US"
  }
}
```

### Impression Event

```json
{
  "event_type": "recommendation_impression",
  "request_id": "req_123",
  "user_id": "usr_1",
  "surface": "home",
  "item_ids": ["vid_rag", "vid_moderation"],
  "ranker_version": "ranker-v4",
  "feature_version": "features-v9",
  "experiment_bucket": "ranker_b"
}
```

### Feedback Event

```json
{
  "event_type": "recommendation_click",
  "request_id": "req_123",
  "user_id": "usr_1",
  "item_id": "vid_rag",
  "position": 1,
  "dwell_time_ms": 42000
}
```

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Duplicate idempotency key | Return stored response and mark it as replayed |
| Unsupported surface | Return `policy_denied` before feature or candidate reads |
| Feature store timeout | Use fallback, cached features, or anonymous/default features based on policy |
| Candidate service timeout | Use fallback list or cached candidates |
| Ranker timeout | Use fallback or lightweight ranker if the surface allows degraded serving |
| No eligible candidates | Return fallback recommendations and reason code |
| Audit failure | Alert operations; avoid silently losing serving evidence |
| Feedback stream failure | Buffer or retry asynchronously without blocking serving |

## Security, Privacy, and Policy

Recommendation systems can expose sensitive inference about users. Production controls should include:

- tenant isolation for feature reads and candidate retrieval
- user consent and privacy policy enforcement
- limits on sensitive attributes used by ranking
- age and region eligibility rules
- exclusion lists for blocked or moderated content
- raw feature minimization in logs
- stable policy and model versions
- explainable reason codes for audit and debugging
- fairness and quality checks before model rollout

## Observability

Track:

- request volume by surface
- p50, p95, and p99 latency by stage
- fallback rate and fallback reason
- candidate counts before and after eligibility filtering
- empty-result rate
- ranker timeout rate
- click-through rate
- hide/report rate
- long-term retention metrics
- model version and experiment bucket performance
- audit write failures
- feature freshness and missing-feature rate

Observability should separate serving health from product quality. A fast system that recommends unsafe or irrelevant items is still failing.

## Reference Implementation Shape

The runnable reference lab lives in [examples/ai-gateway/labs/07-06-real-time-recommendation](../../examples/ai-gateway/labs/07-06-real-time-recommendation/).

```text
examples/ai-gateway/labs/07-06-real-time-recommendation/
  README.md                 quick start, behavior examples, run/test commands
  IMPLEMENTATION_GUIDE.md   code navigation path and calling sequence
  PRODUCTION_HARDENING.md   production options and trade-offs
  production_reference.py   commented production contracts
  app/
    service.py              recommendation orchestration and control gates
    schemas.py              request, feature, item, ranking, response, audit dataclasses
    features.py             in-memory online feature store
    candidates.py           in-memory candidate retrieval
    policy.py               request validation and eligibility filters
    ranking.py              deterministic ranker with score components
    fallback.py             popular fallback recommendations
    audit.py                in-memory serving audit events
  tests/
    test_real_time_recommendation.py
```

Recommended code reading path:

1. `tests/test_real_time_recommendation.py`: read behavior expectations first.
2. `app/schemas.py`: understand the typed request, feature, item, ranking, and response contracts.
3. `app/service.py`: read `RealTimeRecommendationService.recommend()` from top to bottom.
4. `app/features.py`: see how online features are retrieved.
5. `app/candidates.py`: see how candidate retrieval limits the item set.
6. `app/policy.py`: inspect request and eligibility filters.
7. `app/ranking.py`: see how scoring explains each recommended item.
8. `app/fallback.py`: see how low-latency degraded serving works.
9. `app/audit.py`: see terminal serving evidence.

## Design Trade-Offs

| Decision | Option A | Option B | Recommendation |
| --- | --- | --- | --- |
| Feature computation | Compute during request | Precompute online features | Precompute for real-time serving |
| Candidate retrieval | Search full catalog | Retrieve bounded candidate sets | Use candidate generators before ranking |
| Policy filtering | Let model learn restrictions | Enforce hard filters outside model | Keep eligibility deterministic |
| Fallback | Return empty response | Return safe popular/editorial list | Use explicit fallback with reason codes |
| Ranking model | One model for all surfaces | Surface-specific rankers | Start shared, split when metrics justify it |
| Feedback | Synchronous writes | Async event stream | Use async stream; serving should not block |

## Production Hardening Checklist

- Online feature store has freshness and timeout controls.
- Candidate sources are versioned and observable.
- Eligibility rules are audited and testable.
- Ranker versions are deployed through experiment gates.
- Fallback lists are curated and policy-safe.
- Impression and feedback events use stable schemas.
- Sensitive attributes are minimized and governed.
- Model rollout includes offline evaluation and production guardrails.
- Monitoring covers latency, relevance, safety, fallback, and feedback quality.

## Related Material

- [Real-time Recommendation Lab](../../examples/ai-gateway/labs/07-06-real-time-recommendation/)
- [Real-time Recommendation Diagram Package](../diagrams/real-time-recommendation/)
- [Cost and Latency Management Pattern](../patterns/cost-and-latency-management.md)
- [AI Gateway Example](../../examples/ai-gateway/)
