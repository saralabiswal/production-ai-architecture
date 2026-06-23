# Evaluation Harness Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  subgraph Triggers[Execution Triggers]
    Dev[Developer Laptop]
    CI[CI Pipeline]
    Scheduled[Nightly Regression]
  end

  subgraph Runtime[Evaluation Runtime]
    Runner[Evaluation Runner]
    Candidate[Candidate Adapter]
    Checks[Deterministic Checks]
    Judge[Judge Adapter]
    Gate[Gate Evaluator]
  end

  subgraph Stores[Stores and Artifacts]
    Dataset[(Golden Dataset)]
    Baseline[(Baseline Reports)]
    Report[(Evaluation Report)]
    Audit[(Release Evidence)]
  end

  subgraph Ops[Operations]
    Dashboard[Quality Dashboard]
    Alerts[Regression Alerts]
    Replay[Failure Replay]
  end

  Dev --> Runner
  CI --> Runner
  Scheduled --> Runner
  Dataset --> Runner
  Runner --> Candidate
  Runner --> Checks
  Runner --> Judge
  Checks --> Gate
  Judge --> Gate
  Baseline --> Gate
  Gate --> Report
  Report --> Audit
  Report --> Dashboard
  Gate --> Alerts
  Report --> Replay

  classDef trigger fill:#f8fafc,stroke:#64748b,color:#172033,stroke-width:1.5px;
  classDef runtime fill:#ecfeff,stroke:#0f766e,color:#134e4a,stroke-width:1.5px;
  classDef store fill:#fff7ed,stroke:#b45309,color:#7c2d12,stroke-width:1.5px;
  classDef ops fill:#f0fdf4,stroke:#15803d,color:#14532d,stroke-width:1.5px;
  class Dev,CI,Scheduled trigger;
  class Runner,Candidate,Checks,Judge,Gate runtime;
  class Dataset,Baseline,Report,Audit store;
  class Dashboard,Alerts,Replay ops;
```
