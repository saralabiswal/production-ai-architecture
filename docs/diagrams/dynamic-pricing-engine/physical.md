# Dynamic Pricing Engine Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  Merchant[Pricing Admin or Product System] --> API[Pricing API]
  API --> Service[Dynamic Pricing Service]
  Service --> Features[(Feature Store)]
  Service --> Model[Pricing Model or Optimizer]
  Service --> Policy[Policy Engine]
  Service --> Review[Review Workflow]
  Service --> Catalog[(Price Catalog)]
  Service --> Audit[(Audit Store)]
  Reviewer[Reviewer] --> Review
  Monitoring[Metrics and Alerts] --> Service
```

## Design Notes

- The feature store owns demand, inventory, competitor, and product signals.
- The policy engine owns rules that must not be hidden inside model code.
- The price catalog receives only approved prices.
- Review and audit are operational dependencies, not optional logs.
