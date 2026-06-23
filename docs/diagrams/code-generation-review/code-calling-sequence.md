# Code Generation and Review Code Calling Sequence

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
  participant Test as test_code_generation_review.py
  participant Req as CodeGenerationRequest
  participant S as CodeGenerationReviewService
  participant Policy as policy.py
  participant Repo as InMemoryCodeRepository
  participant Gen as DeterministicCodeGenerator
  participant Review as StaticCodeReviewer
  participant Runner as DeterministicTestRunner
  participant Audit as AuditLog
  Test->>Req: 01. CodeGenerationRequest(...)
  Test->>S: 02. run(request)
  S->>Policy: 03. evaluate_request(request)
  S->>Repo: 04. snapshot(target_files)
  S->>Gen: 05. generate(request, snapshots)
  S->>Review: 06. review(changes)
  S->>Policy: 07. evaluate_review(changes, findings)
  alt Blocker finding
    S->>S: 08a. build policy_denied result
  else Review warning
    S->>S: 08b. build needs_review result
  else Clean but auto_merge false
    S->>S: 09c. build review_ready result
  else Clean and auto_merge true
    S->>Runner: 10d. run(changes)
    alt Tests fail
      S->>S: 11e. build tests_failed result
    else Tests pass
      S->>Repo: 12f. merge(changes)
      S->>S: 13f. build merged result
    end
  end
  S->>Audit: 14. write(AuditEvent)
  S-->>Test: 15. CodeGenerationResult
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| `02` | `CodeGenerationReviewService.run()` | Orchestrates one generated-code review workflow. | `CodeGenerationRequest` | `CodeGenerationResult` |
| `03` | `evaluate_request()` | Blocks invalid or forbidden target requests. | Request | `ReviewDecision` |
| `04` | `InMemoryCodeRepository.snapshot()` | Loads bounded repository context. | Target paths | `list[FileSnapshot]` |
| `05` | `DeterministicCodeGenerator.generate()` | Produces inspectable changes. | Request and snapshots | `list[GeneratedChange]` |
| `06` | `StaticCodeReviewer.review()` | Finds blocker and warning issues. | Generated changes | `list[ReviewFinding]` |
| `07` | `evaluate_review()` | Converts findings into policy outcome. | Changes and findings | `ReviewDecision` |
| `10d` | `DeterministicTestRunner.run()` | Checks generated code before merge. | Generated changes | `list[TestResult]` |
| `12f` | `InMemoryCodeRepository.merge()` | Writes accepted changes. | Generated changes | None |
| `14` | `AuditLog.write()` | Records terminal decision metadata. | `AuditEvent` | None |
