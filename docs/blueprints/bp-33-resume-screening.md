# BP-33 AI Resume Screening for 100K Applications per Week

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | BP-33 |
| Area | Governance |
| Difficulty | Hard |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

Resume screening at 100K applications per week requires automation, but the system must remain explainable, fair, and auditable. The safest architecture separates parsing, protected-attribute redaction, job-criteria scoring, policy thresholds, recruiter review, and audit.

Core principle:

> Screening automation should rank against explicit job criteria, not hide hiring decisions inside an opaque model.

## Core Requirements

- Accept high-volume application screening requests.
- Normalize resumes into job-relevant fields.
- Redact protected attributes before scoring.
- Score candidates against explicit role criteria.
- Enforce required-skill gates.
- Route borderline candidates to human review.
- Audit score, status, reason codes, criteria version, and model version.
- Replay duplicate requests without duplicate review packets or audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/resume-screening/logical.md)

```text
Application
  -> Redaction
  -> Criteria scoring
  -> Screening policy
  -> Recruiter review if needed
  -> Audit
  -> Screening decision
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/resume-screening/runtime-sequence.md)

1. Applicant tracking system submits an application.
2. Screening service checks idempotency.
3. Redactor removes protected attributes.
4. Scorer evaluates explicit job criteria.
5. Policy maps score and missing requirements to workflow status.
6. Borderline candidates route to recruiter review.
7. Audit records decision and reason codes.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Duplicate request | Return prior decision with replay flag |
| Missing required skill | Return `rejected` with explicit missing-skill reason |
| Borderline score | Return `needs_review` and create review packet |
| Strong match | Return `shortlisted` |
| Protected attributes present | Redact before scoring and audit redaction reason |

## Security and Governance

- Keep protected attributes out of scorer inputs.
- Version job criteria, scoring models, and policy thresholds.
- Measure adverse impact at each funnel stage.
- Route borderline and disputed cases to human review.
- Log only necessary candidate evidence.
- Preserve audit records for disputes and compliance.

## Reference Implementation Shape

The runnable reference lab lives in [examples/governance-moderation/labs/bp-33-resume-screening](../../examples/governance-moderation/labs/bp-33-resume-screening/).

```text
examples/governance-moderation/labs/bp-33-resume-screening/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    redaction.py
    scoring.py
    policy.py
    review.py
    audit.py
  tests/
    test_resume_screening.py
```

## Related Material

- [Resume Screening Lab](../../examples/governance-moderation/labs/bp-33-resume-screening/)
- [Resume Screening Diagram Package](../diagrams/resume-screening/)
- [Governance Moderation Example](../../examples/governance-moderation/)
