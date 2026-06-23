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
  Request[Learning Request] --> Service[Learning Assistant Service]
  Service --> Idem[Idempotency Check]
  Idem --> Policy[Consent and Integrity Policy]
  Policy --> Assess[Diagnostic Assessment]
  Assess --> Catalog[Content Recommendation]
  Catalog --> Plan[Adaptive Learning Plan]
  Plan --> Tutor[Tutor Response]
  Tutor --> Progress[Progress Update]
  Progress --> Audit[Audit]
  Audit --> Response[Stable Learning Response]
```
