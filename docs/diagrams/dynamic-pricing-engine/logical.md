# Dynamic Pricing Engine Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Request[Pricing Request] --> Service[Dynamic Pricing Service]
  Service --> Recommender[Price Recommender]
  Recommender --> Guardrails[Margin and Fairness Guardrails]
  Guardrails --> Review[Human Review]
  Guardrails --> Audit[Audit]
  Review --> Audit
  Audit --> Response[Pricing Decision]
```

## Design Notes

- The recommender is advisory; it does not publish prices directly.
- Guardrails enforce business, fairness, and large-change rules.
- Review is a normal outcome for sensitive price changes.
- Audit stores the final status and reason codes.
