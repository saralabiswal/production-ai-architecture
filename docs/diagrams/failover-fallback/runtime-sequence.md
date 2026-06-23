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
  participant S as Failover Service
  participant R as Route Table
  participant H as Health
  participant P as Primary Provider
  participant F as Fallback Provider
  participant A as Audit
  C->>S: Submit model request
  S->>S: Check idempotency key
  S->>R: Resolve primary route
  S->>H: Can call primary?
  alt Primary unavailable
    S->>R: Resolve fallback route
    S->>F: Call fallback
    S->>A: Write degraded audit
    S-->>C: degraded
  else Primary available
    S->>P: Call primary
    alt Primary succeeds
      S->>A: Write completed audit
      S-->>C: completed
    else Primary fails
      S->>H: Record failure
      S->>R: Resolve fallback route
      S->>F: Call fallback
      S->>A: Write degraded or failed audit
      S-->>C: degraded/provider_failed
    end
  end
```
