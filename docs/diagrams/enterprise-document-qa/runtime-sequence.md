# Enterprise Document Q&A Runtime Sequence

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
  participant U as User
  participant S as Q&A Service
  participant I as Idempotency Store
  participant P as Request Policy
  participant R as Retriever
  participant E as Evidence Checks
  participant C as Composer
  participant A as Audit
  U->>S: Ask document question
  S->>I: Check idempotency key
  alt Existing result
    I-->>S: Stored answer
    S-->>U: Replayed answer
  else New question
    S->>P: Evaluate request
    alt Denied
      S->>A: Write policy_denied
      S-->>U: policy_denied
    else Allowed
      S->>R: Search with filters and identity
      R-->>S: Allowed hits + denied count
      alt No accessible evidence
        S->>A: Write no_answer
        S-->>U: no_answer
      else Evidence found
        S->>E: Check freshness and conflicts
        alt Needs review
          S->>A: Write needs_review
          S-->>U: needs_review
        else Evidence accepted
          S->>C: Compose answer from citations
          C-->>S: Grounded answer
          S->>A: Write answered
          S-->>U: answered
        end
      end
    end
  end
```
