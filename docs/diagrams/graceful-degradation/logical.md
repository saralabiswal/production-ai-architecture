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
  Request[Request] --> Service[Graceful Degradation Service]
  Service --> Model[Preferred Model]
  Model --> Cache[Cached Fallback]
  Cache --> Risk[Risk Review Gate]
  Risk --> Template[Template Fallback]
  Risk --> Review[Human Review Queue]
  Template --> Audit[Audit]
  Review --> Audit
  Audit --> Response[Completed Degraded Queued or Unavailable]
```
