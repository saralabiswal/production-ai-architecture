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
  Client[Application] --> Gateway[AI Gateway]
  Gateway --> Routes[Route Table]
  Gateway --> Health[Provider Health Service]
  Gateway --> Circuit[(Circuit State)]
  Gateway --> Primary[Primary Provider]
  Gateway --> Fallback[Fallback Provider]
  Gateway --> Audit[(Audit Store)]
  Gateway --> Metrics[Provider Metrics]
  Ops[Operations] --> Health
  Ops --> Routes
```
