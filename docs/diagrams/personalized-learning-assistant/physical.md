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
  App[Student App] --> API[Learning Assistant API]
  API --> Service[Learning Assistant Service]
  Service --> Consent[Consent Service]
  Service --> Policy[Safety and Integrity Policy]
  Service --> Mastery[(Mastery Store)]
  Service --> Catalog[(Content Catalog)]
  Service --> Tutor[Model-backed Tutor]
  Service --> Progress[(Progress Store)]
  Service --> Audit[(Audit Store)]
  Service --> Metrics[Learning Metrics]
  Teacher[Teacher Dashboard] --> Progress
```
