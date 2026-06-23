# Resume Screening Runtime Sequence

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
  participant A as Applicant System
  participant S as Screening Service
  participant R as Redactor
  participant M as Scorer
  participant P as Policy
  participant Q as Review Queue
  participant U as Audit

  A->>S: Submit application
  S->>S: Check idempotency key
  alt Duplicate request
    S-->>A: Return saved decision with replayed=true
  else New request
    S->>R: Redact protected attributes
    R-->>S: Redacted resume and reasons
    S->>M: Score against job criteria
    M-->>S: Score and evidence reasons
    S->>P: Apply screening policy
    alt Needs review
      S->>Q: Create recruiter-review packet
      S->>U: Write needs_review audit
      S-->>A: needs_review
    else Shortlisted or rejected
      S->>U: Write terminal audit
      S-->>A: Screening decision
    end
  end
```

## Design Notes

- Idempotency keeps retry storms from creating duplicate reviewer work.
- Redaction evidence is preserved as reason codes without feeding protected data into scoring.
- Review is used for borderline cases.
