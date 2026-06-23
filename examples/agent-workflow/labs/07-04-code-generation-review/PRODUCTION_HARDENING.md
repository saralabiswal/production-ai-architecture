# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for code generation and review. A production system needs stronger controls around repository access, generation boundaries, review automation, human approvals, testing, merge policy, audit, and operations.

Reference code sketch: [production_reference.py](production_reference.py)

## Repository Access

- Use short-lived credentials scoped to one repository and branch.
- Load only explicit files or retrieved context needed for the task.
- Respect branch protections, code owners, and required checks.
- Never let generated code write directly to protected branches.

## Generation Boundary

- Treat Large Language Model output as untrusted until reviewed.
- Store prompts, selected context hashes, model ID, and generated diff metadata for audit.
- Limit diff size, file count, dependency changes, migration files, and generated binary artifacts.
- Separate generation from merge authority.

## Static Review

- Run formatters, linters, type checks, security scanners, secret scanners, dependency scanners, and policy checks.
- Block unsafe primitives such as dynamic execution, shell injection, credential literals, and insecure network calls.
- Require human review for authentication, authorization, encryption, payments, data deletion, deployment, infrastructure, and database migration paths.
- Preserve stable reason codes for reporting.

## Testing and Validation

- Require relevant tests for source changes.
- Run targeted tests plus broader regression suites based on touched paths.
- Run tests in isolated sandboxes with resource limits.
- Do not merge if generated tests are missing, skipped, flaky, or failing.

## Human Review

- Create pull requests for review-ready generated changes.
- Attach generated summary, risk tags, static findings, test output, and trace ID.
- Require code-owner approval for sensitive paths.
- Track false approvals and false rejections for evaluation.

## Merge and Idempotency

- Use idempotency keys so retries do not create duplicate pull requests or merge twice.
- Merge only through repository-native merge APIs after required checks pass.
- Store terminal results and pull request IDs.
- Re-run policy if source branch changes before merge.

## Audit and Compliance

- Write immutable audit events for request, user, repository, target files, model, findings, tests, approval, merge status, and trace ID.
- Avoid storing secret source contents in audit logs.
- Keep generated diffs and review decisions reproducible.
- Support rollback and incident investigation.

## Operations

- Monitor generation volume, review-required rate, denial rate, failed-test rate, merge rate, rollback rate, and security finding rate.
- Alert on policy bypass attempts, secret findings, repeated failed merges, and audit write failures.
- Maintain runbooks for disabling auto-merge, rotating credentials, and reverting generated changes.
