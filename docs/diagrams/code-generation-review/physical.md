# Code Generation and Review Physical Architecture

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
    IDE[IDE Extension]
    Issue[Issue Tracker]
    CLI[Developer CLI]
  end
  subgraph Runtime[Generation Runtime]
    API[Code Generation API]
    Service[CodeGenerationReviewService]
    Generator[Model or Deterministic Generator]
    Policy[Request and Review Policy]
  end
  subgraph Repo[Repository Layer]
    Source[Source Repository]
    PR[Pull Request Service]
    Owners[Code Owners]
  end
  subgraph Review[Review and Validation]
    Static[Static Analysis]
    Secret[Secret Scanner]
    Tests[CI Test Runner]
  end
  subgraph Governance[Governance]
    Audit[(Audit Store)]
    Metrics[Metrics and Traces]
  end
  IDE --> API
  Issue --> API
  CLI --> API
  API --> Service
  Service --> Source
  Service --> Generator
  Service --> Policy
  Service --> Static
  Static --> Secret
  Service --> Tests
  Policy --> Owners
  Service --> PR
  Service --> Audit
  Service --> Metrics
```

## Read Notes

- Production systems should create pull requests, not silently merge generated code.
- Repository permissions and branch protection remain authoritative.
- Static analysis and continuous integration are separate gates.
