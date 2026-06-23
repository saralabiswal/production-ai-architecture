# Resume Screening Code Calling Sequence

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
  participant Test as test_resume_screening.py
  participant Req as ScreeningRequest
  participant Service as ResumeScreeningService
  participant Redact as ResumeRedactor
  participant Score as ResumeScorer
  participant Policy as ScreeningPolicy
  participant Review as ScreeningReviewQueue
  participant Audit as AuditLog

  Test->>Req: 01. ScreeningRequest(...)
  Test->>Service: 02. screen(request)
  Service->>Service: 03. check idempotency result
  Service->>Redact: 04. redact(request.resume)
  Redact-->>Service: 05. redacted_resume, redaction_reasons
  Service->>Score: 06. score(redacted_resume, request.job)
  Score-->>Service: 07. ScreeningScore
  Service->>Policy: 08. decide(score, redaction_reasons)
  Policy-->>Service: 09. status and reason codes
  opt status == needs_review
    Service->>Review: 10. enqueue(request, score, reasons)
  end
  Service->>Audit: 11. write(request, status, score, reasons)
  Service-->>Test: 12. ScreeningDecision
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `ScreeningRequest(...)` | Build one application request. | Job and resume profile. | Request object. |
| 02 | `ResumeScreeningService.screen()` | Orchestrate redaction, scoring, policy, review, and audit. | Screening request. | Screening decision. |
| 04 | `ResumeRedactor.redact()` | Remove protected attributes before scoring. | Resume profile. | Redacted resume and reasons. |
| 06 | `ResumeScorer.score()` | Score explicit role criteria. | Resume and job. | Screening score. |
| 08 | `ScreeningPolicy.decide()` | Convert score into workflow outcome. | Score and redaction reasons. | Status and reasons. |
| 10 | `ScreeningReviewQueue.enqueue()` | Create recruiter-review packet. | Request, score, reasons. | Review packet. |
| 11 | `AuditLog.write()` | Persist terminal evidence. | Request, status, score, reasons. | Audit event. |
