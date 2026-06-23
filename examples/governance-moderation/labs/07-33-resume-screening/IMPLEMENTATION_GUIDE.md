# Resume Screening Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [ResumeScreeningService.screen()](app/service.py) and [test_resume_screening.py](tests/test_resume_screening.py).

## Mental Model

Resume screening is governed ranking, not uncontrolled automation.

```text
Screening request
  -> protected-attribute redaction
  -> criteria scoring
  -> policy threshold
  -> human review if borderline
  -> audit
```

The system should make candidate movement explainable through job-relevant criteria and should avoid using protected attributes as scoring inputs.

## Main Gates

1. **Idempotency gate**: duplicate keys return the original screening decision.
2. **Redaction gate**: protected attributes are removed before scoring.
3. **Required-skill gate**: missing required skills reject with explicit reasons.
4. **Scoring gate**: preferred skills, experience, and education contribute bounded points.
5. **Review gate**: borderline candidates route to recruiter review.
6. **Audit gate**: terminal status, score, and reason codes are recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `redaction.py` | Protected-attribute removal |
| `scoring.py` | Explainable criteria scoring |
| `policy.py` | Threshold and review policy |
| `review.py` | Recruiter-review packet |
| `audit.py` | Evidence record |
| `schemas.py` | Typed contracts |

## Walkthrough

Read the files in this order:

1. `schemas.py`: understand candidate, job, score, and decision objects.
2. `redaction.py`: see what is removed before scoring.
3. `scoring.py`: inspect the scoring formula and reason codes.
4. `policy.py`: see how scores become shortlisted, review, or rejected.
5. `service.py`: follow the full orchestration and idempotency behavior.
6. `tests/test_resume_screening.py`: connect each branch to an executable case.

## Learning Exercises

1. Add per-role threshold configuration.
2. Add adverse-impact reporting by stage.
3. Add reviewer decision outcomes.
4. Add structured resume parsing from unstructured text.
5. Add a holdout path where recruiters see candidates before automation.
