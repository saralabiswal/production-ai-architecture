# Code Generation and Review Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light code generation and review system for blueprint `BP-04`.

It is intentionally not a fully autonomous coding agent. The lab treats generated code as untrusted output that must pass request policy, static review, merge policy, optional human review, deterministic tests, audit, and idempotency before it can land.

## What It Demonstrates

- bounded repository context loading
- deterministic code generation as a stand-in for Large Language Model output
- generated code represented as inspectable changes
- static review before tests or merge
- blocker findings for unsafe generated code
- warning findings that require human review
- test requirement for source changes
- security-sensitive owner review
- default review-ready mode without repository writes
- auto-merge only after review and tests pass
- idempotent replay to prevent duplicate merges

## Module Map

```text
app/
  service.py       code-generation review orchestration and control gates
  schemas.py       request, snapshot, change, finding, decision, test, response dataclasses
  repository.py    in-memory repository snapshot and merge boundary
  generator.py     deterministic generated-code producer
  review.py        static code review checks
  policy.py        request and review policy decisions
  testing.py       deterministic test runner
  audit.py         in-memory terminal audit events
tests/
  test_code_generation_review.py
```

## Recommended Code Reading Path

Start with the behavior before reading every helper module:

1. `tests/test_code_generation_review.py`: see the expected generation and review scenarios.
2. `app/schemas.py`: understand request, change, finding, decision, test, and response objects.
3. `app/service.py`: read `CodeGenerationReviewService.run()` from top to bottom.
4. `app/generator.py`: see deterministic generated changes.
5. `app/review.py`: inspect blocker and warning findings.
6. `app/policy.py`: inspect request and review policy.
7. `app/testing.py`: see the final pre-merge test gate.
8. `app/repository.py`: see snapshot and merge behavior.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/code-generation-review/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/code-generation-review/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-04-code-generation-and-review/tests
```

Expected result:

```text
Ran 7 tests
OK
```

## Behavior Examples

Safe generation:

- request asks for divide-by-zero validation
- generator changes source and adds a matching test
- static review has no findings
- tests pass
- auto-merge writes changes to the repository

Default review mode:

- same safe generation request
- `auto_merge=false`
- system returns `review_ready`
- repository is not written

Unsafe generated code:

- generated code contains `eval(...)`
- static review emits blocker `unsafe_eval`
- workflow returns `policy_denied`
- tests and merge do not run

Missing test:

- generated source-only logging change has no test change
- static review emits warning `missing_test_change`
- workflow returns `needs_review`

Security-sensitive file:

- generated change touches `auth.py`
- static review emits `security_owner_review`
- workflow returns `needs_review`

Failing tests:

- generated tests contain a deterministic failure marker
- static review passes
- tests fail
- merge is blocked

Idempotent replay:

- repeated request uses the same idempotency key
- original terminal result is returned with `replayed=true`
- repository merge count does not increase

## Relationship to BP-01

The [AI Coding Agent Lab](../bp-01-ai-coding-agent/) teaches a broader agent workflow: request policy, file context, patch planning, staged tests, and commit.

This lab focuses specifically on generated-code review: generated output is inspected for unsafe patterns, missing tests, owner review requirements, and test failures before merge.

## Related Blueprint and Pattern

- [BP-04 Code Generation and Review](../../../../docs/blueprints/bp-04-code-generation-and-review.md)
- [Agent Orchestration Pattern](../../../../docs/patterns/agent-orchestration.md)
- [Diagram Package](../../../../docs/diagrams/code-generation-review/)
- [Agent Workflow Example](../../)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
