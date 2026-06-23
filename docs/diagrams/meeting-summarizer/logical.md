# Logical View

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Request[Summarization Request] --> Service[Meeting Summarizer]
  Service --> Policy[Access and Priority Policy]
  Policy --> Scheduler[Batch Scheduler]
  Scheduler --> Chunking[Transcript Chunking]
  Chunking --> Map[Chunk Summaries]
  Map --> Reduce[Reduced Summary]
  Reduce --> Actions[Action Extraction]
  Actions --> Audit[Audit]
  Audit --> Response[Summary Response]
```
