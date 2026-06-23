# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for automated code migration. A production system needs stronger controls around source indexing, transform safety, dependency analysis, tests, staged rollout, ownership, rollback, and review.

Reference code sketch: [production_reference.py](production_reference.py)

## Migration Planning

- Inventory repositories, languages, frameworks, dependencies, owners, and test coverage.
- Use migration recipes with versioned preconditions and postconditions.
- Require explicit file or package scope.

## Transform Safety

- Prefer parser/AST transforms for mechanical migrations.
- Treat model-generated patches as untrusted proposals.
- Run static analysis before tests.
- Block unsafe constructs and unresolved TODO markers.

## Validation

- Run unit, integration, lint, typecheck, and smoke tests.
- Use staged rollout and canary deployments for runtime migrations.
- Track before/after behavior and performance.

## Review and Ownership

- Route changes to code owners.
- Require human approval for large, risky, or cross-boundary migrations.
- Keep generated patch summaries and evidence packets.

## Rollback and Audit

- Store migration batch ID, commit IDs, tool versions, prompt versions, test results, reviewers, and rollout status.
- Support rollback or forward-fix plans.
