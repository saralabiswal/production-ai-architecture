# Enterprise RAG Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  subgraph Sources[Source Systems]
    Wiki[Wiki]
    Drive[Document Store]
    CRM[CRM Knowledge]
  end

  subgraph Ingestion[Ingestion Runtime]
    Connector[Source Connectors]
    Parser[Parser and Extractor]
    Chunker[Chunking Worker]
    Writer[Index Writer]
  end

  subgraph Serving[RAG Serving Runtime]
    API[RAG API]
    Identity[Identity and Groups]
    Filter[ACL and Metadata Filter]
    Retrieve[Retriever]
    Compose[Answer and Citation Composer]
  end

  subgraph Stores[Stateful Stores]
    DocStore[(Document Metadata)]
    Index[(Chunk Index)]
    ACLStore[(ACL Snapshot)]
    Eval[(Eval Cases)]
    Audit[(Query Audit)]
  end

  subgraph Ops[Operations]
    Freshness[Freshness Monitor]
    Metrics[Metrics and Logs]
    Replay[Retrieval Replay]
  end

  Wiki --> Connector
  Drive --> Connector
  CRM --> Connector
  Connector --> Parser --> Chunker --> Writer
  Writer --> DocStore
  Writer --> Index
  Writer --> ACLStore
  API --> Identity --> Filter --> Retrieve --> Compose
  ACLStore --> Filter
  DocStore --> Filter
  Index --> Retrieve
  Compose --> Audit
  Eval --> Replay
  Audit --> Replay
  DocStore --> Freshness
  API --> Metrics

  classDef source fill:#f8fafc,stroke:#64748b,color:#172033,stroke-width:1.5px;
  classDef ingest fill:#eff6ff,stroke:#2563eb,color:#172033,stroke-width:1.5px;
  classDef serve fill:#ecfeff,stroke:#0f766e,color:#134e4a,stroke-width:1.5px;
  classDef store fill:#fff7ed,stroke:#b45309,color:#7c2d12,stroke-width:1.5px;
  classDef ops fill:#f0fdf4,stroke:#15803d,color:#14532d,stroke-width:1.5px;
  class Wiki,Drive,CRM source;
  class Connector,Parser,Chunker,Writer ingest;
  class API,Identity,Filter,Retrieve,Compose serve;
  class DocStore,Index,ACLStore,Eval,Audit store;
  class Freshness,Metrics,Replay ops;
```
