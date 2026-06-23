# Code Generation and Review Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  User[Engineer or Ticket] --> API[Code Generation API]
  API --> Idem[Idempotency Check]
  Idem --> RequestPolicy[Request Policy]
  RequestPolicy --> Context[Repository Context]
  Context --> Generator[Code Generator]
  Generator --> Changes[Inspectable Changes]
  Changes --> StaticReview[Static Review]
  StaticReview --> ReviewPolicy[Review Policy]
  ReviewPolicy -->|blocker| Denied[Policy Denied]
  ReviewPolicy -->|warning| HumanReview[Needs Review]
  ReviewPolicy -->|clean| ReviewReady[Review Ready]
  ReviewReady --> Tests[Tests]
  Tests -->|fail| Failed[Tests Failed]
  Tests -->|pass| Merge[Merge]
  Denied --> Audit[Audit]
  HumanReview --> Audit
  Failed --> Audit
  Merge --> Audit
```

## Read Notes

- Generated code is proposed output, not approval.
- Static review runs before tests and merge.
- Merge is the final controlled side effect.
