# Multi-agent Workflow System Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  Client[Client] --> API[Workflow API]
  API --> State[(Workflow State Store)]
  API --> Planner[Planner Service]
  Planner --> Queue[(Task Queue)]
  Queue --> Workers[Agent Workers]
  Workers --> Tools[Tool Gateway]
  Workers --> State
  State --> Reconcile[Conflict Detector]
  Reconcile --> Review[Review Workflow]
  Reconcile --> Audit[(Audit Store)]
  Ops[Metrics and Traces] --> Workers
```

## Design Notes

- Durable state is required for retries and replay.
- Agent workers can scale by role.
- The tool gateway centralizes tool authorization and side-effect controls.
- Conflict detection runs over stored outputs.
