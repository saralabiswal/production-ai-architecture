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
  participant S as Migration Service
  participant P as Policy
  participant R as Repository
  participant M as Planner
  participant T as Transform
  participant V as Review
  participant CI as Tests
  participant A as Audit
  C->>S: Submit migration request
  S->>P: Validate request
  S->>R: Snapshot files
  S->>M: Build migration plan
  S->>T: Transform files
  S->>V: Static review
  alt Needs review or denied
    S->>A: Audit terminal result
    S-->>C: review or denied
  else Auto merge
    S->>CI: Run tests
    S->>R: Merge changes
    S->>A: Audit merged result
    S-->>C: merged
  end
```
