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
  Client[Application] --> Router[Global Traffic Router]
  Router --> USE[US East Gateway]
  Router --> USW[US West Gateway]
  Router --> EUW[EU West Gateway]
  USE --> USEP[US East Provider]
  USW --> USWP[US West Provider]
  EUW --> EUWP[EU West Provider]
  Policy[(Replicated Policy Store)] --> USE
  Policy --> USW
  Policy --> EUW
  Audit[(Regional Audit Stores)] --> DR[Audit Replication]
  Ops[Operations] --> Router
```
