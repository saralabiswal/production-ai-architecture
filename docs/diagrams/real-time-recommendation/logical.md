# Real-time AI Recommendation Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Client[Product Surface] --> API[Recommendation API]
  API --> Idem[Idempotency Check]
  Idem --> Policy[Request Policy]
  Policy --> Budget[Latency Budget]
  Budget --> Features[Online Features]
  Budget --> Fallback[Popular Fallback]
  Features --> Candidates[Candidate Retrieval]
  Candidates --> Eligibility[Eligibility Filters]
  Eligibility --> Ranker[Ranker]
  Ranker --> Audit[Audit]
  Fallback --> Audit
  Audit --> Response[Stable Response]
```

## Read Notes

- Hard policy filters run before ranking.
- Low-latency fallback is an explicit serving path.
- Audit records served and fallback recommendations.
