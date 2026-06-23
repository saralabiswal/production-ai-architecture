# Evaluation Harness Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Cases[Golden Evaluation Cases]
  Candidate[Candidate AI System]

  subgraph Harness[Evaluation Harness Boundary]
    Runner[Evaluation Runner]
    Expected[Expected-Term Checks]
    Grounded[Groundedness Checks]
    Citations[Citation Checks]
    Safety[Forbidden-Term Checks]
    Judge[Judge Adapter]
    Aggregate[Report Aggregator]
    Gate[Release Gate]
  end

  Report[Evaluation Report]
  Release[Release Decision]

  Cases --> Runner
  Candidate --> Runner
  Runner --> Expected
  Runner --> Grounded
  Runner --> Citations
  Runner --> Safety
  Runner --> Judge
  Expected --> Aggregate
  Grounded --> Aggregate
  Citations --> Aggregate
  Safety --> Aggregate
  Judge --> Aggregate
  Aggregate --> Report --> Gate --> Release

  classDef input fill:#f8fafc,stroke:#64748b,color:#172033,stroke-width:1.5px;
  classDef harness fill:#ecfeff,stroke:#0f766e,color:#134e4a,stroke-width:1.5px;
  classDef check fill:#eff6ff,stroke:#2563eb,color:#172033,stroke-width:1.5px;
  classDef result fill:#f0fdf4,stroke:#15803d,color:#14532d,stroke-width:1.5px;
  class Cases,Candidate input;
  class Runner,Aggregate,Gate harness;
  class Expected,Grounded,Citations,Safety,Judge check;
  class Report,Release result;
```
