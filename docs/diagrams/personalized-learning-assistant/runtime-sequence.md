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
  participant S as Learning Assistant
  participant P as Policy
  participant A as Assessor
  participant K as Catalog
  participant L as Planner
  participant T as Tutor
  participant G as Progress
  participant U as Audit
  C->>S: Submit learning request
  S->>S: Check idempotency key
  S->>P: Evaluate consent and integrity
  alt Denied
    S->>U: Write policy_denied audit
    S-->>C: policy_denied
  else Allowed
    S->>A: Assess target skill and level
    S->>K: Recommend content
    S->>L: Build adaptive plan
    S->>T: Compose tutor response
    S->>G: Write progress event
    S->>U: Write completed audit
    S-->>C: Learning response
  end
```
