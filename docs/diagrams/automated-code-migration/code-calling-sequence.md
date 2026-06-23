# Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_automated_code_migration.py
  participant Req as MigrationRequest
  participant Service as AutomatedCodeMigrationService
  participant Policy as policy.py
  participant Repo as InMemoryRepository
  participant Planner as MigrationPlanner
  participant Transform as MigrationTransformEngine
  participant Review as MigrationReviewer
  participant Tests as MigrationTestRunner
  participant Audit as AuditLog
  Test->>Req: 01. MigrationRequest(...)
  Test->>Service: 02. run(request)
  Service->>Policy: 03. evaluate_request(request)
  Service->>Repo: 04. snapshot(target_files)
  Service->>Planner: 05. plan(request, files)
  Service->>Transform: 06. transform(plan, files)
  Service->>Review: 07. review(changes)
  Service->>Policy: 08. evaluate_findings(...)
  opt auto_merge
    Service->>Tests: 09. run(changes)
    Service->>Repo: 10. merge(changes)
  end
  Service->>Audit: 11. write(...)
  Service-->>Test: 12. MigrationResult
```
