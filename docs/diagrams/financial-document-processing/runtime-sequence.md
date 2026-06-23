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
  participant S as Processing Service
  participant P as Policy
  participant K as Classifier
  participant X as Extractor
  participant V as Validator
  participant R as Review
  participant A as Audit
  C->>S: Submit document
  S->>S: Check idempotency key
  S->>P: Validate access
  alt Denied
    S->>A: Write policy_denied audit
    S-->>C: policy_denied
  else Allowed
    S->>K: Classify document
    S->>X: Extract fields
    S->>V: Validate fields
    alt Needs review
      S->>R: Create review packet
      S->>A: Write needs_review audit
      S-->>C: needs_review
    else Valid
      S->>A: Write completed audit
      S-->>C: completed
    end
  end
```
