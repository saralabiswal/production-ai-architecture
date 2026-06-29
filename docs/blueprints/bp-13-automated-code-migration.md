# BP-13 Design an AI System for Automated Code Migration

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
| ID | BP-13 |
| Area | AI System Design |
| Difficulty | Hard |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

An automated code migration system applies large-scale framework, API, language, or dependency changes across repositories with controlled scope, review, testing, rollout, and rollback.

The production challenge is not generating code. The system must inventory affected files, apply repeatable migration recipes, treat generated changes as untrusted, run static review, route risky changes to owners, execute tests, merge only after gates pass, and audit every outcome.

Core principle:

> Automated migration should behave like a bounded code agent: scoped, reviewable, test-gated, and auditable.

## Core Requirements

- Accept a migration request with migration name, explicit target files, idempotency key, and auto-merge flag.
- Enforce a migration allowlist and safe path policy.
- Snapshot only requested files.
- Build a migration plan with steps and impacted files.
- Apply deterministic or model-proposed transforms.
- Review transformed code for blockers and warnings.
- Require human review for risky changes.
- Run tests before auto-merge.
- Merge only after policy, review, and tests pass.
- Replay retries without duplicate merges or audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/automated-code-migration/logical.md)

```text
Migration request
  -> Request policy
  -> Repository snapshot
  -> Migration plan
  -> Transform engine
  -> Static review
  -> Test gate
  -> Merge gate
  -> Audit
  -> Migration result
```

## Technical Architecture

[Physical architecture diagram](../diagrams/automated-code-migration/physical.md)

| Component | Responsibility |
| --- | --- |
| Migration Console | Starts scoped migration requests |
| Migration API | Validates identity, scope, and request shape |
| Recipe Registry | Stores approved migration recipes |
| Repository Service | Snapshots files and creates pull requests |
| Transform Engine | Applies mechanical or model-proposed changes |
| Static Review | Finds blockers and review-worthy warnings |
| Continuous Integration | Runs tests, lint, typecheck, and smoke suites |
| Code Owner Review | Approves risky or large changes |
| Audit Store | Records recipe, changed files, findings, tests, and status |

## Runtime Flow

[Runtime sequence diagram](../diagrams/automated-code-migration/runtime-sequence.md)

1. Client submits a migration request.
2. Service checks idempotency key.
3. Request policy validates migration name and target paths.
4. Repository service snapshots target files.
5. Planner builds migration plan.
6. Transform engine creates proposed changes.
7. Reviewer finds blockers and warnings.
8. Blockers deny the migration; warnings route to review.
9. If auto-merge is enabled, tests run.
10. Passing tests allow merge.
11. Audit records terminal evidence.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Unsupported migration | Deny before repository access |
| Unsafe path | Deny before snapshot |
| No changes | Deny with `no_changes` |
| Static blocker | Deny before tests or merge |
| Warning finding | Route to human review |
| Tests fail | Do not merge |
| Retry | Return stored result without duplicate merge |

## Reference Implementation Shape

The runnable reference lab lives in [examples/agent-workflow/labs/bp-13-automated-code-migration](../../examples/agent-workflow/labs/bp-13-automated-code-migration/).

```text
examples/agent-workflow/labs/bp-13-automated-code-migration/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    repository.py
    policy.py
    planner.py
    transform.py
    review.py
    testing.py
    audit.py
  tests/
    test_automated_code_migration.py
```

## Design Trade-Offs

| Decision | Option A | Option B | Recommendation |
| --- | --- | --- | --- |
| Scope | Whole repo by default | Explicit file/package scope | Require explicit scope |
| Transform | Free-form generation | Recipe-driven transform | Prefer recipes and AST transforms |
| Merge | Automatic after generation | Review/test-gated merge | Gate every merge |
| Review | Optional | Required for findings | Route warnings and owners |
| Retry | Re-run and merge again | Idempotent result | Use idempotency |

## Related Material

- [Automated Code Migration Lab](../../examples/agent-workflow/labs/bp-13-automated-code-migration/)
- [Automated Code Migration Diagram Package](../diagrams/automated-code-migration/)
- [Agent Workflow Example](../../examples/agent-workflow/)
