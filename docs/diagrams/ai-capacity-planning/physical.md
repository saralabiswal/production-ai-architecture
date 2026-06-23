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
  Planner[Capacity Planner] --> Forecasts[(Forecast Store)]
  Planner --> Inventory[(Capacity Inventory)]
  Planner --> Quotas[Provider Quota APIs]
  Planner --> Autoscaling[Autoscaling Policy]
  Planner --> Finance[Cost Forecast]
  Planner --> Audit[(Audit Store)]
  Metrics[Usage Metrics] --> Forecasts
  Ops[Platform Ops] --> Planner
```
