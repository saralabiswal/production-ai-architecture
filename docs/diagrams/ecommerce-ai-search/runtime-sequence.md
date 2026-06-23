# Runtime Sequence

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
  participant S as Search Service
  participant P as Policy
  participant R as Retriever
  participant K as Ranker
  participant G as Answer Composer
  participant A as Audit
  C->>S: Submit search request
  S->>S: Check idempotency key
  S->>P: Evaluate search intent
  alt Denied
    S->>A: Write policy_denied audit
    S-->>C: policy_denied
  else Allowed
    S->>R: Retrieve product candidates
    S->>K: Filter and rank products
    S->>G: Compose grounded answer
    S->>A: Write completed/no_results audit
    S-->>C: Search response
  end
```
