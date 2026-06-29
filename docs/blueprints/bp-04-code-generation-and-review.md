# BP-04 Design a Code Generation and Review System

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
| ID | BP-04 |
| Area | AI System Design |
| Difficulty | Medium |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

A code generation and review system helps engineers produce implementation changes from tickets, prompts, or development tasks while keeping repository safety controls intact.

The production challenge is not generating code. The hard part is preventing generated code from bypassing review, tests, security checks, ownership rules, branch protections, and audit. Generated code should be treated as untrusted proposed output until deterministic controls and human approvals decide whether it can land.

## Problem Definition

The system must accept a code-generation request, load bounded repository context, generate inspectable changes, review those changes, run tests, route risky changes to human reviewers, and merge only when policy and repository checks pass.

The design must handle:

- repository authorization
- bounded source context
- prompt and generated diff audit
- unsafe generated patterns
- missing tests
- sensitive file paths
- dependency and migration risk
- code-owner review
- continuous integration checks
- idempotent retries
- pull request creation and merge controls

## Core Requirements

### Functional Requirements

- Accept a code-generation goal with tenant, user, repository, branch, target files, and idempotency key.
- Validate request policy before repository context loading.
- Load only explicit target file context.
- Generate inspectable changes, not direct repository writes.
- Run static review before tests or merge.
- Block unsafe generated code.
- Route warning findings to human review.
- Require tests for source changes.
- Run deterministic checks before merge.
- Merge only through controlled repository APIs or pull requests.
- Store terminal results by idempotency key.
- Write audit events for generation, review, tests, and merge decisions.

### Non-Functional Requirements

- Default mode should produce review-ready changes, not direct merges.
- Generated code must not bypass branch protection or code-owner rules.
- Security-sensitive paths must require human review.
- Review reason codes must be stable enough for reporting.
- Test execution must run in isolated environments.
- Audit must preserve traceability without leaking secrets.

## Logical Architecture

[Logical architecture diagram](../diagrams/code-generation-review/logical.md)

```text
Engineer or ticket
-> Code Generation API
-> Idempotency check
-> Request policy
-> Repository context
-> Code generator
-> Inspectable changes
-> Static review
-> Review policy
-> needs_review / review_ready / policy_denied
-> tests
-> merge
-> audit
```

Key principle:

> Code generation is not code approval. The generator proposes; policy, review, tests, owners, and repository protections decide whether code can land.

## Technical Architecture

[Physical architecture diagram](../diagrams/code-generation-review/physical.md)

| Component | Responsibility |
| --- | --- |
| Code Generation API | Accept goal, repository, branch, files, and idempotency metadata |
| Identity and Repository Auth | Verify user can request work on the repository and branch |
| Context Loader | Read bounded source files and metadata |
| Code Generator | Produce structured generated changes |
| Static Review | Run lint, safety, secret, dependency, and ownership checks |
| Review Policy | Convert findings into deny, review, or allow decisions |
| Pull Request Service | Create reviewable changes instead of direct writes |
| Test Runner | Execute targeted and required continuous integration checks |
| Merge Controller | Merge only after policy, tests, and approvals pass |
| Audit Store | Record request, context hashes, findings, tests, approvals, and merge outcome |
| Metrics and Traces | Monitor quality, latency, failures, and risk trends |

## Runtime Flow

[Runtime sequence diagram](../diagrams/code-generation-review/runtime-sequence.md)

1. User submits a code-generation request with target files and idempotency key.
2. The service checks whether the idempotency key already has a terminal result.
3. Request policy validates goal, target files, and forbidden paths.
4. Repository context loader reads only explicit target files.
5. Generator produces inspectable changes.
6. Static review scans generated changes.
7. Review policy denies blocker findings.
8. Warning findings route to human review.
9. Clean changes return `review_ready` unless auto-merge is allowed.
10. Tests run before merge.
11. Failed tests return `tests_failed`.
12. Passing tests and policy allow merge or pull request completion.
13. Terminal result is stored by idempotency key.
14. Audit event is written.

## Data Model

### Code Generation Request

```json
{
  "tenant_id": "tnt_demo",
  "user_id": "usr_1",
  "request_id": "req_1",
  "goal": "add divide-by-zero validation",
  "target_files": ["calculator.py", "tests/test_calculator.py"],
  "idempotency_key": "idem_123",
  "auto_merge": false
}
```

### Generated Change

```json
{
  "path": "calculator.py",
  "before": "def divide(a, b):\n    return a / b\n",
  "after": "def divide(a, b):\n    if b == 0:\n        raise ValueError(\"division by zero\")\n    return a / b\n",
  "summary": "Add divide-by-zero validation.",
  "risk_tags": ["source_change"]
}
```

### Review Finding

```json
{
  "severity": "blocker",
  "code": "unsafe_eval",
  "message": "Generated code contains forbidden pattern `eval(`.",
  "path": "app.py"
}
```

### Response Statuses

| Status | Meaning |
| --- | --- |
| `review_ready` | Generated change passed automated review but was not merged |
| `needs_review` | Human review is required before merge |
| `policy_denied` | Request or generated code violated policy |
| `tests_failed` | Generated code failed pre-merge tests |
| `merged` | Generated code passed review and tests and was merged |

## API and Event Contracts

### Request Contract

```http
POST /v1/code-generation/review
Authorization: Bearer <token>
Idempotency-Key: idem_123
Content-Type: application/json
```

```json
{
  "repository": "payments-service",
  "base_ref": "main",
  "goal": "add validation for empty payment method",
  "target_files": ["payments/validation.py", "tests/test_validation.py"],
  "auto_merge": false
}
```

### Audit Event

```json
{
  "request_id": "req_1",
  "status": "needs_review",
  "changed_files": ["auth.py"],
  "reason_codes": ["security_owner_review"]
}
```

## Failure Handling

- Duplicate idempotency keys return the original terminal result.
- Forbidden paths are denied before repository context loading.
- Unsafe generated code is denied before tests.
- Source changes without tests route to review.
- Security-sensitive paths route to owner review.
- Failed tests block merge.
- Repository API failures should return a retryable typed status.
- Audit write failures should alert operations and avoid silent success.
- Merge should re-check branch state and policy if the base branch changed.

## Security, Privacy, and Policy

Generated code can affect production systems. Production policy should include:

- repository authorization
- branch protection enforcement
- forbidden path checks
- secret scanning
- unsafe dynamic execution detection
- dependency change review
- migration review
- authentication and authorization owner review
- infrastructure and deployment review
- generated diff size limits
- isolated test execution
- immutable audit

The system should never let a model or generator decide that a protected branch can be written directly.

## Observability

Track:

- request status
- generation latency
- review latency
- test latency
- changed file count
- diff size
- finding codes
- review-required rate
- policy-denial rate
- test-failure rate
- merge rate
- rollback rate
- security finding rate
- trace ID across request, generator, review, tests, repository, and audit

## Evaluation

Maintain golden code-generation tasks by risk class:

- simple source and test change
- source change without tests
- unsafe generated code
- security-sensitive file change
- dependency update
- database migration
- failing generated tests
- forbidden path request

Measure:

- correctness of generated changes
- review finding precision
- review finding recall
- test relevance
- false auto-merge rate
- false review-required rate
- time to human approval
- rollback rate after merge

## Capacity and Scaling

Scaling concerns include:

- repository read volume
- generation model latency and cost
- static analysis runtime
- test runner concurrency
- pull request volume
- code-owner queue length
- audit storage volume

Common production optimizations:

- cache repository snapshots by commit SHA
- run targeted tests based on changed paths
- shard test execution by repository
- precompute code-owner and policy metadata
- batch low-risk review checks
- rate-limit generation requests by tenant and repository

## Runnable Lab

The runnable lab is:

[Code Generation and Review Lab](../../examples/agent-workflow/labs/bp-04-code-generation-and-review/)

It demonstrates the core control path with deterministic code and tests:

- request policy
- bounded repository snapshots
- generated changes
- static review blockers
- review-required warnings
- missing-test routing
- security-sensitive owner review
- deterministic tests
- auto-merge after gates pass
- idempotent replay

## Related Patterns and Examples

- [Agent Orchestration Pattern](../patterns/agent-orchestration.md)
- [AI Coding Agent Lab](../../examples/agent-workflow/labs/bp-01-ai-coding-agent/)
- [Code Generation and Review Diagrams](../diagrams/code-generation-review/)
