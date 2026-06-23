# Agent Workflow Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Client[Product App or Operator]

  subgraph Workflow[Agent Workflow Boundary]
    API[Workflow API]
    Idem[Idempotency Check]
    RequestPolicy[Request Policy]
    Planner[Planner]
    PlanPolicy[Plan Policy]
    Review[Human Review Gate]
    Executor[Tool Executor]
    Result[Result Builder]
  end

  subgraph Tools[Tool Layer]
    Search[search_knowledge]
    Draft[draft_response]
    Ticket[create_ticket]
  end

  subgraph State[State and Governance]
    Checkpoints[(Checkpoint Store)]
    ReviewQueue[(Review Queue)]
    Audit[(Trace and Audit)]
  end

  Client --> API --> Idem --> RequestPolicy --> Planner --> PlanPolicy --> Review
  Review -->|approved or low risk| Executor --> Result
  Review -->|review required| ReviewQueue
  Executor --> Search
  Executor --> Draft
  Executor --> Ticket
  Idem --> Checkpoints
  Executor --> Checkpoints
  Result --> Checkpoints
  RequestPolicy --> Audit
  PlanPolicy --> Audit
  Executor --> Audit
  Result --> Client

  classDef boundary fill:#ecfeff,stroke:#0f766e,color:#134e4a,stroke-width:1.5px;
  classDef tool fill:#eff6ff,stroke:#2563eb,color:#172033,stroke-width:1.5px;
  classDef state fill:#fff7ed,stroke:#b45309,color:#7c2d12,stroke-width:1.5px;
  classDef terminal fill:#f8fafc,stroke:#64748b,color:#172033,stroke-width:1.5px;
  class API,Idem,RequestPolicy,Planner,PlanPolicy,Review,Executor,Result boundary;
  class Search,Draft,Ticket tool;
  class Checkpoints,ReviewQueue,Audit state;
  class Client terminal;
```
