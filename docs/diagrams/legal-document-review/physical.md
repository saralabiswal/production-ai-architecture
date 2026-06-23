# Physical View

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  Portal[Legal Portal] --> API[Review API]
  API --> Service[Legal Review Service]
  Service --> Access[Matter Access Service]
  Service --> Extractor[Clause Extractor]
  Service --> Playbook[(Playbook Store)]
  Service --> Counsel[Counsel Review Queue]
  Service --> Audit[(Audit Store)]
  Counsel --> Reviewer[Legal Counsel]
```
