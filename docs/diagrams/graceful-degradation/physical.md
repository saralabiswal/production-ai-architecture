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
  App[Application] --> Gateway[AI Gateway]
  Gateway --> Policy[Fallback Policy]
  Gateway --> Model[Preferred Model Provider]
  Gateway --> Cache[(Last Known Good Cache)]
  Gateway --> Templates[(Template Store)]
  Gateway --> Review[Human Review Queue]
  Gateway --> Audit[(Audit Store)]
  Gateway --> Metrics[Degradation Metrics]
  Ops[Operations] --> Policy
  Reviewers[Reviewers] --> Review
```
