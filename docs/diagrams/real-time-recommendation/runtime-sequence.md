# Real-time AI Recommendation Runtime Sequence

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
  participant C as Client
  participant S as Recommendation Service
  participant I as Idempotency Store
  participant F as Feature Store
  participant R as Candidate Store
  participant P as Policy
  participant M as Ranker
  participant A as Audit
  C->>S: Request recommendations
  S->>I: Check idempotency key
  alt Existing result
    I-->>S: Stored response
    S-->>C: Replayed response
  else New request
    alt Budget too small
      S->>S: Build popular fallback
      S->>A: Write fallback audit
      S-->>C: fallback
    else Personalized path
      S->>F: Read online features
      S->>R: Retrieve candidates
      S->>P: Apply eligibility filters
      alt No eligible candidates
        S->>S: Build popular fallback
        S->>A: Write fallback audit
        S-->>C: fallback
      else Eligible candidates
        S->>M: Rank candidates
        S->>A: Write served audit
        S-->>C: served recommendations
      end
    end
  end
```
