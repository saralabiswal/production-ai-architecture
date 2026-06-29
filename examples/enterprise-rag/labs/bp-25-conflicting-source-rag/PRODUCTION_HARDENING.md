# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates conflict-aware RAG behavior. A production system needs stronger claim extraction, source governance, conflict policy, reviewer feedback, and observability.

Reference code sketch: [production_reference.py](production_reference.py)

## Retrieval and Claims

- Use hybrid retrieval with source metadata and access filters.
- Extract structured claims with spans, confidence, source IDs, and timestamps.
- Normalize comparable facts before conflict detection.
- Preserve source evidence for every claim.

## Conflict Policy

- Route high-impact conflicts to review.
- Prefer authoritative or newer sources only when policy allows automatic resolution.
- Keep conflict explanations visible to users and reviewers.
- Track resolved conflicts and feed corrections back to source owners.

## Governance

- Version source authority rules.
- Audit claims, citations, conflict groups, reviewer outcomes, and final answer text.
- Notify source owners when documents disagree.

## Observability

- Track conflict rate, no-answer rate, reviewer queue age, resolved conflict count, source-system quality, and answer override rate.
