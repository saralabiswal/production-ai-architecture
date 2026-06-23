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
  participant S as RAG Service
  participant R as Retriever
  participant X as Conflict Detector
  participant G as Answer Composer
  participant A as Audit
  C->>S: Ask question
  S->>S: Check idempotency key
  S->>R: Retrieve accessible evidence
  S->>X: Analyze claims
  alt Claims conflict
    S->>G: Compose review-required answer
    S->>A: Write needs_review audit
    S-->>C: needs_review
  else Claims agree
    S->>G: Compose answer
    S->>A: Write answered audit
    S-->>C: answered
  end
```
