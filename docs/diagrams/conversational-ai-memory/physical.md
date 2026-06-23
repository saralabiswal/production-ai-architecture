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
  Client[Chat Client] --> API[Conversation API]
  API --> Service[Memory Orchestrator]
  Service --> Consent[Consent Service]
  Service --> Classifier[Memory Classifier]
  Service --> Session[(Session Store)]
  Service --> Memory[(Durable Memory Store)]
  Service --> Prompt[Prompt Assembler]
  Prompt --> Model[LLM Provider]
  Service --> Audit[(Audit Store)]
  Service --> Metrics[Memory Metrics]
  User[User Memory Settings] --> Consent
  User --> Memory
```
