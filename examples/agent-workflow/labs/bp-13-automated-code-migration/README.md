# Automated Code Migration Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light automated code migration workflow for blueprint `BP-13`.

It is intentionally not a free-form code generator. The service owns a bounded migration workflow around request policy, repository snapshot, migration planning, deterministic transforms, static review, tests, merge gate, audit, and idempotent replay.

## What It Demonstrates

- migration allowlist policy
- explicit target file scope
- repository snapshot boundary
- migration planning
- deterministic source transform
- static review before tests or merge
- human-review routing for warnings
- test gate before auto-merge
- idempotent merge behavior
- audit events for denied, review-ready, needs-review, failed, and merged outcomes

## Module Map

```text
app/
  service.py       migration orchestration and control gates
  schemas.py       request, file, plan, change, finding, test, result, audit dataclasses
  repository.py    in-memory repository snapshot and merge boundary
  policy.py        request and review policy
  planner.py       deterministic migration plan
  transform.py     old_framework to FastAPI transform
  review.py        static blocker and warning review
  testing.py       deterministic migration smoke tests
  audit.py         in-memory terminal audit events
tests/
  test_automated_code_migration.py
```

## Recommended Code Reading Path

1. `tests/test_automated_code_migration.py`: see expected migration scenarios.
2. `app/schemas.py`: understand request, plan, change, finding, test, and result objects.
3. `app/service.py`: read `AutomatedCodeMigrationService.run()` from top to bottom.
4. `app/policy.py`: inspect migration allowlist and review decisions.
5. `app/repository.py`: see snapshot and merge boundaries.
6. `app/planner.py`: see migration planning.
7. `app/transform.py`: inspect deterministic transform.
8. `app/review.py` and `app/testing.py`: see safety checks before merge.
9. `app/audit.py`: see terminal evidence.

## Run Tests

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-13-automated-code-migration/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/automated-code-migration/diagrams.html)
- [Blueprint BP-13](../../../../docs/blueprints/bp-13-automated-code-migration.md)
