# Governance Moderation Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Content[User Content]

  subgraph Governance[Moderation Governance Boundary]
    API[Moderation API]
    Classifier[Safety Classifier]
    Policy[Moderation Policy]
    Evidence[Evidence Packet Builder]
    Action[Action Router]
  end

  subgraph Outcomes[Decision Outcomes]
    Allow[Allow]
    Block[Block]
    Review[Reviewer Queue]
    Escalate[Escalation Queue]
    Appeal[Appeal Flow]
  end

  subgraph Records[Governance Records]
    Audit[(Audit Log)]
    EvidenceStore[(Evidence Store)]
    ReviewHistory[(Review History)]
  end

  Content --> API --> Classifier --> Policy --> Action
  Policy --> Evidence
  Evidence --> EvidenceStore
  Action -->|low severity| Allow
  Action -->|high severity| Block
  Action -->|medium severity| Review
  Action -->|critical severity| Escalate
  Block --> Appeal
  Review --> ReviewHistory
  Escalate --> ReviewHistory
  Appeal --> ReviewHistory
  Action --> Audit
  Appeal --> Audit

  classDef boundary fill:#ecfeff,stroke:#0f766e,color:#134e4a,stroke-width:1.5px;
  classDef outcome fill:#eff6ff,stroke:#2563eb,color:#172033,stroke-width:1.5px;
  classDef record fill:#fff7ed,stroke:#b45309,color:#7c2d12,stroke-width:1.5px;
  classDef terminal fill:#f8fafc,stroke:#64748b,color:#172033,stroke-width:1.5px;
  class API,Classifier,Policy,Evidence,Action boundary;
  class Allow,Block,Review,Escalate,Appeal outcome;
  class Audit,EvidenceStore,ReviewHistory record;
  class Content terminal;
```
