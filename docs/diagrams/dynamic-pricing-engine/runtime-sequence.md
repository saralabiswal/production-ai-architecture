# Dynamic Pricing Engine Runtime Sequence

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
  participant S as Pricing Service
  participant M as Recommender
  participant G as Guardrails
  participant R as Review
  participant A as Audit

  C->>S: Submit pricing request
  S->>S: Check idempotency key
  alt Duplicate request
    S-->>C: Return saved decision with replayed=true
  else New request
    S->>M: Recommend price
    M-->>S: Price recommendation and reasons
    S->>G: Evaluate margin, fairness, and change size
    alt Policy denied
      S->>A: Write policy_denied event
      S-->>C: policy_denied
    else Needs review
      S->>R: Create review packet
      S->>A: Write needs_review event
      S-->>C: needs_review
    else Approved
      S->>A: Write approved event
      S-->>C: approved
    end
  end
```

## Design Notes

- Idempotency is first because retries must not duplicate review packets.
- The model-like recommender runs before deterministic guardrails.
- Denied, reviewed, and approved decisions all produce audit evidence.
