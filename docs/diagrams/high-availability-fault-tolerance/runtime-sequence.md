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
  participant S as HA Service
  participant D as Dependency Health
  participant B as Load Balancer
  participant I as Gateway Instance
  participant A as Audit
  C->>S: Submit gateway request
  S->>S: Check idempotency key
  S->>D: Check critical dependencies
  alt Critical dependency down
    S->>A: Write unavailable audit
    S-->>C: unavailable
  else Critical dependencies healthy
    S->>D: Check noncritical dependencies
    S->>B: Choose healthy instance
    S->>I: Handle request
    alt Instance fails
      S->>B: Choose another healthy instance
      S->>I: Retry request
    end
    S->>A: Write completed/degraded audit
    S-->>C: completed or degraded
  end
```
