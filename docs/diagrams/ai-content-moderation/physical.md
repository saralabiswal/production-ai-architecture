# AI Content Moderation Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  subgraph Clients[Content Sources]
    Posts[Community Posts]
    Chat[Chat Messages]
    Ads[Ads]
  end
  subgraph Runtime[Moderation Runtime]
    API[Moderation API]
    Service[ContentModerationService]
    Classifier[Classifier or Guardrail Providers]
    Policy[Policy Engine]
  end
  subgraph State[State and Workflow]
    Review[(Review Queue)]
    Quarantine[(Quarantine Store)]
    Strikes[(User Strike Store)]
    Appeals[(Appeals Queue)]
  end
  subgraph Governance[Governance]
    Audit[(Audit Store)]
    Metrics[Metrics and Traces]
  end
  Posts --> API
  Chat --> API
  Ads --> API
  API --> Service
  Service --> Classifier
  Service --> Policy
  Service --> Review
  Service --> Quarantine
  Service --> Strikes
  Service --> Appeals
  Service --> Audit
  Service --> Metrics
```
