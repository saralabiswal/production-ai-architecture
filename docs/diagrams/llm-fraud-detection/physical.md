# Physical View

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  Payment[Payment Processor] --> API[Fraud Decision API]
  API --> Service[Fraud Detection Service]
  Service --> Features[(Online Feature Store)]
  Service --> Rules[Signal and Hard Rule Engine]
  Service --> Gateway[LLM or AI Gateway]
  Gateway --> Ollama[Optional Local Ollama]
  Gateway --> Cloud[Governed Cloud Model]
  Service --> Policy[Decision Policy Engine]
  Service --> Cases[Fraud Case System]
  Service --> Controls[Payment Control System]
  Service --> Audit[(Audit Store)]
  Service --> Metrics[Metrics and Traces]
  Cases --> Analyst[Fraud Analyst Workflow]
  Analyst --> Outcomes[Resolution Outcomes]
  Outcomes --> Evaluation[Model and Policy Evaluation]
```
