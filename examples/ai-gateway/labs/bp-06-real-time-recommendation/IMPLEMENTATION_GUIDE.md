# Real-time AI Recommendation Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Real-time AI Recommendation lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/real-time-recommendation/code-calling-sequence.md) for the numbered runtime flow
- [RealTimeRecommendationService.recommend()](app/service.py) as the main code path
- [test_real_time_recommendation.py](tests/test_real_time_recommendation.py) as executable proof of behavior

## Mental Model

Real-time recommendation is a low-latency serving pipeline.

The system should not spend the request path doing expensive feature computation or unbounded model work. It should read online features, retrieve candidates, enforce eligibility, rank what remains, fall back safely when the latency budget is too small, and audit the decision.

Main idea:

```text
Recommendation request
  -> idempotency check
  -> request policy
  -> latency budget check
  -> online feature lookup
  -> candidate retrieval
  -> eligibility filtering
  -> ranking
  -> fallback if needed
  -> audit
  -> stable response
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_real_time_recommendation.py](tests/test_real_time_recommendation.py) | Executable recommendation scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | Request, item, feature, ranked result, response, and audit contracts | You want the data shapes. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/features.py](app/features.py) | Online feature store | You want user feature lookup behavior. |
| [app/candidates.py](app/candidates.py) | Candidate retrieval | You want candidate source behavior. |
| [app/policy.py](app/policy.py) | Request validation and eligibility filters | You want serving policy. |
| [app/ranking.py](app/ranking.py) | Deterministic ranker | You want explainable scoring. |
| [app/fallback.py](app/fallback.py) | Popular fallback | You want degraded serving behavior. |
| [app/audit.py](app/audit.py) | Serving audit trail | You want terminal decision evidence. |

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `RecommendationRequest(...)` in tests | Builds user, surface, event, budget, and idempotency key. | Tests show the external contract first. |
| 02 | `RealTimeRecommendationService.recommend()` | Main method; read top to bottom. | This is where serving becomes executable. |
| 03 | `evaluate_request()` | Blocks malformed requests. | Bad requests stop before serving work. |
| 04 | `features.get()` | Reads online user features. | Request path needs precomputed low-latency data. |
| 05 | `candidates.retrieve()` | Gets candidate items. | Ranking should not scan every item. |
| 06 | `eligible_items()` | Removes blocked, recent, and age-restricted items. | Policy filters happen before ranking. |
| 07 | `ranker.rank()` | Scores eligible candidates. | Ranking works only on allowed candidates. |
| 09 | `popular_fallback()` | Returns safe popular items. | Low-latency systems need graceful degradation. |
| 11 | `audit.write()` | Records terminal serving decision. | Recommendations need traceability. |

## Main Method

Read [RealTimeRecommendationService.recommend()](app/service.py) in one sitting.

It has five control gates:

1. **Idempotency gate**: repeated keys return stored results.
2. **Request policy gate**: malformed requests stop early.
3. **Latency fallback gate**: very small budgets use popular fallback.
4. **Eligibility gate**: blocked, recent, and age-restricted items are removed.
5. **Audit gate**: every terminal serving decision is recorded.

## Learning Exercises

1. Add experiment buckets and compare ranker versions.
2. Add diversity constraints so the top results are not all one category.
3. Add an exploration slot for new items.
4. Add a feature-staleness check.
5. Add a model-backed ranker behind the same `rank()` boundary.
