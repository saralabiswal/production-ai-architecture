# Governance Moderation Physical Architecture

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
    App[Community App]
    Stream[Live Stream Processor]
    Admin[Reviewer Console]
  end

  subgraph Runtime[Moderation Runtime]
    API[Moderation API]
    Classifier[Classifier Service]
    Policy[Policy Engine]
    Evidence[Evidence Builder]
    ReviewSvc[Review Service]
    AppealSvc[Appeal Service]
  end

  subgraph Stores[Stateful Stores]
    PolicyStore[(Policy Versions)]
    EvidenceStore[(Evidence Packets)]
    ReviewQueue[(Review Queue)]
    Audit[(Append-only Audit)]
    MetricsStore[(Quality Metrics)]
  end

  subgraph Ops[Operations]
    Calibration[Reviewer Calibration]
    Appeals[Appeal Operations]
    Dashboards[Safety Dashboards]
  end

  App --> API
  Stream --> API
  Admin --> ReviewSvc
  API --> Classifier --> Policy --> Evidence
  PolicyStore --> Policy
  Evidence --> EvidenceStore
  Evidence --> ReviewSvc
  ReviewSvc --> ReviewQueue
  AppealSvc --> ReviewQueue
  API --> Audit
  ReviewSvc --> Audit
  AppealSvc --> Audit
  Audit --> MetricsStore
  MetricsStore --> Dashboards
  ReviewQueue --> Calibration
  ReviewQueue --> Appeals

  classDef client fill:#f8fafc,stroke:#64748b,color:#172033,stroke-width:1.5px;
  classDef runtime fill:#ecfeff,stroke:#0f766e,color:#134e4a,stroke-width:1.5px;
  classDef store fill:#fff7ed,stroke:#b45309,color:#7c2d12,stroke-width:1.5px;
  classDef ops fill:#f0fdf4,stroke:#15803d,color:#14532d,stroke-width:1.5px;
  class App,Stream,Admin client;
  class API,Classifier,Policy,Evidence,ReviewSvc,AppealSvc runtime;
  class PolicyStore,EvidenceStore,ReviewQueue,Audit,MetricsStore store;
  class Calibration,Appeals,Dashboards ops;
```
