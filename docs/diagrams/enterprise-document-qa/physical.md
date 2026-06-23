# Enterprise Document Q&A Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  subgraph Clients[Client Layer]
    Portal[Employee Portal]
    Slack[Chat Interface]
    ApiClient[Internal Application]
  end
  subgraph Runtime[Question Answering Runtime]
    API[Q&A API]
    Service[EnterpriseDocumentQaService]
    Policy[Request Policy]
    Composer[Answer Composer]
  end
  subgraph Retrieval[Retrieval Layer]
    Index[Hybrid Search Index]
    Metadata[Metadata Filter]
    Authz[Authorization Filter]
  end
  subgraph Sources[Enterprise Sources]
    Docs[Document Repository]
    CMS[Content Management System]
    PolicyStore[Policy Store]
  end
  subgraph Governance[Governance]
    Audit[(Audit Store)]
    Review[(Review Queue)]
    Metrics[Metrics and Traces]
  end
  Portal --> API
  Slack --> API
  ApiClient --> API
  API --> Service
  Service --> Policy
  Service --> Index
  Index --> Metadata --> Authz
  Docs --> Index
  CMS --> Index
  PolicyStore --> Index
  Service --> Composer
  Service --> Audit
  Service --> Review
  Service --> Metrics
```

## Read Notes

- Ingestion and query-time authorization are separate responsibilities.
- Query-time checks matter because source permissions can change after indexing.
- Audit should preserve chunk IDs and reason codes, not broad free-form logs only.
