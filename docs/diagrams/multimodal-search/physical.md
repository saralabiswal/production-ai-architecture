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
  UI[Search UI] --> API[Search API]
  API --> Service[Search Service]
  Service --> Lexical[(Lexical Index)]
  Service --> Vector[(Vector Index)]
  Service --> Policy[Permission Service]
  Service --> Reranker[Cross-modal Reranker]
  Service --> Audit[(Audit Store)]
  Sources[Documents Images Audio Video] --> Extract[Media Extraction Pipeline]
  Extract --> Embeddings[Embedding Jobs]
  Embeddings --> Lexical
  Embeddings --> Vector
  Feedback[Clicks Opens Hides] --> Stream[Feedback Stream]
  Stream --> Eval[Search Evaluation]
  Eval --> Reranker
```
