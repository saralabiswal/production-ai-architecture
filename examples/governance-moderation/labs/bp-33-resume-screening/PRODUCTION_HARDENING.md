# Resume Screening Production Hardening

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

The lab is deterministic and small. Production resume screening requires strong governance because decisions affect employment opportunities.

## Criteria and Model Governance

- Keep required and preferred criteria explicit, approved, and versioned.
- Separate resume parsing, feature extraction, scoring, policy, and review.
- Track model version, criteria version, and policy version on every decision.
- Validate that criteria are job-related and consistent with hiring policy.

## Fairness and Compliance

- Remove protected attributes and obvious proxies before scoring where possible.
- Measure stage-level adverse impact across legally relevant groups.
- Avoid fully automated rejection where local law or company policy requires human review.
- Preserve evidence for candidate disputes and regulatory inquiries.

## Operations at Scale

- Use queues for ingestion and screening bursts.
- Make screening idempotent by application and job.
- Add backpressure and replay tooling for parser or scorer outages.
- Monitor rejection, shortlist, review, and override rates by role and source.

## Human Review

- Route borderline, disputed, and policy-sensitive cases to recruiters.
- Show reviewers job-relevant evidence and reason codes.
- Capture reviewer identity, outcome, and rationale.
- Sample automated decisions for quality assurance.
