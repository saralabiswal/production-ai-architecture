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
  participant C as Channel
  participant S as Chatbot Service
  participant T as Tenant Registry
  participant P as Policy
  participant Q as Quota
  participant K as Knowledge
  participant A as Audit
  C->>S: Send chat message
  S->>S: Check idempotency key
  S->>T: Load tenant config
  S->>P: Evaluate tenant and channel policy
  alt Denied
    S->>A: Write policy_denied audit
    S-->>C: policy_denied
  else Allowed
    S->>Q: Reserve tenant quota
    S->>K: Search tenant knowledge
    S->>A: Write answered/quota audit
    S-->>C: Chatbot response
  end
```
