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
  UI[Migration Console] --> API[Migration API]
  API --> Service[Migration Orchestrator]
  Service --> Repo[Repository Service]
  Service --> Recipes[(Recipe Registry)]
  Service --> Transform[Transform Engine]
  Service --> Review[Static Review]
  Service --> CI[Continuous Integration]
  Service --> Owners[Code Owner Review]
  Service --> Audit[(Audit Store)]
```
