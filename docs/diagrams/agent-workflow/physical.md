# Agent Workflow Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  subgraph Clients[Client Layer]
    App[Product App]
    Ops[Operator Console]
    Batch[Batch Workflow Job]
  end

  subgraph Runtime[Workflow Runtime]
    API[Workflow API]
    Service[AgentWorkflowService Instances]
    Planner[Planner Component]
    Policy[Policy Module]
    ToolExec[Tool Executor]
  end

  subgraph Tooling[Tool Integrations]
    Knowledge[Knowledge Search]
    Drafting[Drafting Tool]
    Ticketing[Ticket System]
  end

  subgraph Stores[Stateful Stores]
    Idem[(Idempotency Records)]
    Checkpoints[(Workflow Checkpoints)]
    Review[(Review Queue)]
    Audit[(Audit and Trace Store)]
  end

  subgraph OpsLayer[Operations]
    Metrics[Metrics]
    Logs[Structured Logs]
    Replay[Workflow Replay]
  end

  App --> API
  Ops --> API
  Batch --> API
  API --> Service
  Service --> Idem
  Service --> Policy
  Service --> Planner
  Service --> ToolExec
  ToolExec --> Knowledge
  ToolExec --> Drafting
  ToolExec --> Ticketing
  Service --> Checkpoints
  Service --> Review
  Service --> Audit
  Service --> Metrics
  Service --> Logs
  Audit --> Replay

  classDef client fill:#f8fafc,stroke:#64748b,color:#172033,stroke-width:1.5px;
  classDef runtime fill:#ecfeff,stroke:#0f766e,color:#134e4a,stroke-width:1.5px;
  classDef tool fill:#eff6ff,stroke:#2563eb,color:#172033,stroke-width:1.5px;
  classDef store fill:#fff7ed,stroke:#b45309,color:#7c2d12,stroke-width:1.5px;
  classDef ops fill:#f0fdf4,stroke:#15803d,color:#14532d,stroke-width:1.5px;
  class App,Ops,Batch client;
  class API,Service,Planner,Policy,ToolExec runtime;
  class Knowledge,Drafting,Ticketing tool;
  class Idem,Checkpoints,Review,Audit store;
  class Metrics,Logs,Replay ops;
```
