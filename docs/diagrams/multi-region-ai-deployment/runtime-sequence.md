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
  participant S as Multi-region Service
  participant R as Residency Policy
  participant H as Health
  participant L as Replication Lag
  participant P as Provider
  participant A as Audit
  C->>S: Submit AI request
  S->>S: Check idempotency key
  S->>R: Filter eligible regions
  S->>H: Remove unhealthy regions
  S->>L: Remove stale regions
  alt No eligible serving region
    S->>A: Write unavailable audit
    S-->>C: region_unavailable
  else Region selected
    S->>P: Call selected regional stack
    S->>A: Write completed/failed_over audit
    S-->>C: regional response
  end
```
