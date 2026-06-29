# Resume Screening Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a governed resume screening workflow for blueprint `BP-33`.

It demonstrates protected-attribute redaction, explainable scoring, criteria gates, human review, audit, and idempotency.

## What It Demonstrates

- explicit job criteria
- protected-attribute redaction before scoring
- required-skill hard gates
- preferred-skill and experience scoring
- borderline candidate review
- batch screening order preservation
- audit events
- idempotent replay before duplicate review or audit writes

## Module Map

```text
app/
  service.py       resume screening orchestration
  schemas.py       job, resume, score, decision, review, and audit dataclasses
  redaction.py     protected-attribute removal
  scoring.py       explainable criteria scoring
  policy.py        score-to-workflow policy
  review.py        recruiter-review queue
  audit.py         terminal decision evidence
tests/
  test_resume_screening.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/governance-moderation/labs/bp-33-resume-screening/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/resume-screening/diagrams.html)
- [Blueprint BP-33](../../../../docs/blueprints/bp-33-resume-screening.md)
