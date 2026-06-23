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
  App[Meeting App] --> API[Summary API]
  API --> Access[Meeting Access Service]
  API --> Queue[(Summarization Queue)]
  Queue --> Workers[Summary Workers]
  Workers --> Transcript[(Transcript Store)]
  Workers --> Model[Summary Model]
  Workers --> Artifacts[(Summary Store)]
  Workers --> Audit[(Audit Store)]
  Ops[Operations] --> Queue
```
