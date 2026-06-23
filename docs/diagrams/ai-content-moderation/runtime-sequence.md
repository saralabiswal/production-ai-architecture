# AI Content Moderation Runtime Sequence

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
  participant C as Content Source
  participant S as Moderation Service
  participant I as Idempotency Store
  participant M as Classifier
  participant P as Policy
  participant R as Review Queue
  participant Q as Quarantine
  participant U as User Strikes
  participant A as Audit
  C->>S: Submit content
  S->>I: Check idempotency key
  alt Existing result
    I-->>S: Stored result
    S-->>C: Replayed result
  else New content
    S->>M: Classify content
    M-->>S: Safety signals
    S->>P: Decide action
    alt Review
      S->>R: Enqueue pending review
    else Block
      S->>Q: Quarantine content
      S->>U: Add strike
    else Escalate
      S->>R: Enqueue escalated review
      S->>Q: Quarantine content
      S->>U: Add strike
    else Allow
      S->>S: No side effect
    end
    S->>A: Write audit event
    S-->>C: Stable moderation result
  end
```
