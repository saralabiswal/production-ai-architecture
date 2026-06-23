# Logical View

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Request[AI Request] --> Service[Multi-region Service]
  Service --> Residency[Residency Policy]
  Residency --> Health[Region Health]
  Health --> Lag[Replication Lag]
  Lag --> Latency[Latency Selection]
  Latency --> Provider[Regional Provider]
  Provider --> Audit[Audit]
  Audit --> Response[Regional Response]
```
