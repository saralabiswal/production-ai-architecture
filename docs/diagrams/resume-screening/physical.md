# Resume Screening Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  ATS[Applicant Tracking System] --> Ingest[Application Ingestion API]
  Ingest --> Queue[(Screening Queue)]
  Queue --> Service[Resume Screening Workers]
  Service --> Parser[Resume Parser]
  Service --> Redactor[Redaction Service]
  Service --> Model[Screening Model]
  Service --> Policy[Policy Engine]
  Service --> Review[Recruiter Review Workflow]
  Service --> Audit[(Hiring Audit Store)]
  Recruiter[Recruiter] --> Review
  Metrics[Fairness and Operations Metrics] --> Service
```

## Design Notes

- Queues absorb high-volume application bursts.
- Parser, redactor, scorer, and policy are separate deployable concerns.
- The audit store supports disputes, compliance, and replay.
- Metrics must track throughput and decision distribution by stage.
