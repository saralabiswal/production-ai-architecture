# Real-time AI Recommendation Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_real_time_recommendation.py
  participant Req as RecommendationRequest
  participant S as RealTimeRecommendationService
  participant Policy as policy.py
  participant Features as InMemoryFeatureStore
  participant Candidates as CandidateStore
  participant Ranker as DeterministicRanker
  participant Fallback as fallback.py
  participant Audit as AuditLog
  Test->>Req: 01. RecommendationRequest(...)
  Test->>S: 02. recommend(request)
  S->>Policy: 03. evaluate_request(request)
  alt low latency budget
    S->>Fallback: 04a. popular_fallback(...)
  else personalized path
    S->>Features: 04b. get(user_id)
    S->>Candidates: 05b. retrieve(request)
    S->>Policy: 06b. eligible_items(candidates, features)
    alt no eligible candidates
      S->>Fallback: 07c. popular_fallback(...)
    else rankable
      S->>Ranker: 07d. rank(eligible, features, limit)
    end
  end
  S->>Audit: 08. write(AuditEvent)
  S-->>Test: 09. RecommendationResponse
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| `02` | `RealTimeRecommendationService.recommend()` | Orchestrates one serving request. | `RecommendationRequest` | `RecommendationResponse` |
| `03` | `evaluate_request()` | Validates request shape and surface. | Request | `list[str]` errors |
| `04b` | `InMemoryFeatureStore.get()` | Reads online user features. | User ID | `UserFeatures` |
| `05b` | `CandidateStore.retrieve()` | Gets rankable candidates. | Request | `list[CandidateItem]` |
| `06b` | `eligible_items()` | Removes blocked, recent, and age-restricted items. | Candidates and features | Eligible items and reason codes |
| `07d` | `DeterministicRanker.rank()` | Scores eligible candidates. | Eligible items, features, limit | Ranked recommendations |
| `04a/07c` | `popular_fallback()` | Builds safe degraded recommendations. | Item list and limit | Ranked recommendations |
| `08` | `AuditLog.write()` | Records terminal serving decision. | `AuditEvent` | Audit event ID |
