# Automated Code Migration Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [AutomatedCodeMigrationService.run()](app/service.py) and [test_automated_code_migration.py](tests/test_automated_code_migration.py).

## Mental Model

Automated code migration is a bounded code-agent workflow.

The system should not blindly rewrite and merge code. It should inventory the scope, plan the migration, apply deterministic or reviewed transforms, run static review, require human review when risk appears, run tests, merge only when allowed, and write audit evidence.

```text
Migration request
  -> idempotency check
  -> request policy
  -> repository snapshot
  -> migration plan
  -> transform
  -> static review
  -> tests if auto_merge
  -> merge gate
  -> audit
```

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main orchestration flow |
| `schemas.py` | Data contracts |
| `repository.py` | Repository snapshot and merge boundary |
| `policy.py` | Migration and review gates |
| `planner.py` | Migration steps and file inventory |
| `transform.py` | Code rewrite boundary |
| `review.py` | Static blocker and warning checks |
| `testing.py` | Test gate |
| `audit.py` | Terminal evidence |

## Main Gates

1. **Idempotency**: retry does not merge twice.
2. **Request policy**: unsupported or unsafe migration is denied.
3. **Review policy**: blockers deny, warnings route to review.
4. **Test gate**: auto-merge requires passing tests.
5. **Audit**: every terminal status is recorded.

## Learning Exercises

1. Add a second migration type.
2. Add owner-based review routing.
3. Add rollback records.
4. Add AST-based transforms.
5. Add model-generated transform proposals behind a review gate.
