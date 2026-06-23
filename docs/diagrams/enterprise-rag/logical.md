# Enterprise RAG Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Sources[Enterprise Documents]
  User[Authenticated User]

  subgraph Ingestion[Ingestion Path]
    Loader[Document Loader]
    Chunker[Chunking]
    Metadata[Metadata and ACL Capture]
    Index[Index Writer]
  end

  subgraph Query[RAG Query Path]
    API[Query API]
    Filters[Metadata Filters]
    ACL[Permission Filter]
    Retriever[Retriever and Scorer]
    Conflict[Conflict Detector]
    Answer[Answer Builder]
    Citations[Citation Builder]
  end

  Sources --> Loader --> Chunker --> Metadata --> Index
  User --> API --> Filters --> ACL --> Retriever --> Conflict
  Index --> Retriever
  Conflict -->|consistent| Answer --> Citations --> User
  Conflict -->|conflict| Review[Human Review]
  Review --> User

  classDef ingest fill:#eff6ff,stroke:#2563eb,color:#172033,stroke-width:1.5px;
  classDef query fill:#ecfeff,stroke:#0f766e,color:#134e4a,stroke-width:1.5px;
  classDef review fill:#fff7ed,stroke:#b45309,color:#7c2d12,stroke-width:1.5px;
  classDef terminal fill:#f8fafc,stroke:#64748b,color:#172033,stroke-width:1.5px;
  class Loader,Chunker,Metadata,Index ingest;
  class API,Filters,ACL,Retriever,Conflict,Answer,Citations query;
  class Review review;
  class Sources,User terminal;
```
