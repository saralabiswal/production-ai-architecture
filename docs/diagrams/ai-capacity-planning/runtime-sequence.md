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
  participant O as Operator
  participant S as Capacity Service
  participant P as Pool Repository
  participant C as Calculator
  participant A as Audit
  O->>S: Submit workload forecast
  S->>S: Check idempotency key
  S->>P: Load current pool
  S->>C: Calculate tokens, concurrency, replicas
  alt Provider quota gap
    S->>A: Write capacity_gap audit
    S-->>O: request_provider_quota
  else Gateway scale required
    S->>A: Write scale_required audit
    S-->>O: scale_gateway
  else Ready
    S->>A: Write ready audit
    S-->>O: capacity_ready
  end
```
