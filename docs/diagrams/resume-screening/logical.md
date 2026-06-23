# Resume Screening Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Request[Screening Request] --> Service[Resume Screening Service]
  Service --> Redaction[Protected Attribute Redaction]
  Redaction --> Scoring[Criteria Scoring]
  Scoring --> Policy[Screening Policy]
  Policy --> Review[Recruiter Review]
  Policy --> Audit[Audit]
  Review --> Audit
  Audit --> Response[Screening Decision]
```

## Design Notes

- Redaction is before scoring.
- Scoring uses explicit role criteria.
- Borderline candidates are reviewed instead of silently rejected.
- Audit stores score, status, and reason codes.
