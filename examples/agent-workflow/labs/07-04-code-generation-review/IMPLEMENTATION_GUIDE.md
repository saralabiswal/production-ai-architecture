# Code Generation and Review Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Code Generation and Review lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/code-generation-review/code-calling-sequence.md) for the numbered runtime flow
- [CodeGenerationReviewService.run()](app/service.py) as the main code path
- [test_code_generation_review.py](tests/test_code_generation_review.py) as executable proof of behavior

## How to Use This Guide

Read the service path first, then inspect the helper modules behind each gate.

Recommended setup:

1. Open this guide.
2. Open [docs/diagrams/code-generation-review/code-calling-sequence.md](../../../../docs/diagrams/code-generation-review/code-calling-sequence.md).
3. Open [app/service.py](app/service.py).
4. Search the code for `Sequence 01`, `Gate 0`, `Gate 1`, and so on.
5. After each section, run or inspect the matching test in [tests/test_code_generation_review.py](tests/test_code_generation_review.py).

The comments in the code use this format:

```text
Sequence XX: maps code to the code-calling sequence diagram.
Purpose: explains why the method exists.
Gate N: marks an important generated-code review decision.
```

## Mental Model

Code generation is not code approval.

The generator can produce an implementation, but the system should treat that implementation as untrusted until deterministic controls inspect it. Production code generation should separate repository context, generated change creation, static review, policy, human review, test execution, merge, audit, and idempotency.

Main idea:

```text
Code generation request
  -> idempotency check
  -> request policy
  -> repository context snapshot
  -> generated changes
  -> static review
  -> review policy
  -> review_ready / needs_review / policy_denied
  -> tests
  -> merge
  -> audit event
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_code_generation_review.py](tests/test_code_generation_review.py) | Executable generation and review scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | Request, snapshot, change, finding, decision, test, and result contracts | You want to understand the data moving through the workflow. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/repository.py](app/repository.py) | Repository snapshot and merge boundary | You want to see where reads and writes happen. |
| [app/generator.py](app/generator.py) | Deterministic generated-code producer | You want to see generated output before review. |
| [app/review.py](app/review.py) | Static review checks | You want unsafe pattern and review-requirement behavior. |
| [app/policy.py](app/policy.py) | Request and review decisions | You want deterministic allow, deny, or review logic. |
| [app/testing.py](app/testing.py) | Deterministic test runner | You want the final pre-merge gate. |
| [app/audit.py](app/audit.py) | Terminal audit event collector | You want decision evidence. |

## First Reading Pass

Read these methods in order:

1. [tests/test_code_generation_review.py](tests/test_code_generation_review.py): scenario setup and expected outcomes
2. [app/schemas.py](app/schemas.py): `CodeGenerationRequest`, `GeneratedChange`, and `CodeGenerationResult`
3. [app/service.py](app/service.py): `CodeGenerationReviewService.run()`
4. [app/policy.py](app/policy.py): `evaluate_request()` and `evaluate_review()`
5. [app/generator.py](app/generator.py): `DeterministicCodeGenerator.generate()`
6. [app/review.py](app/review.py): `StaticCodeReviewer.review()`
7. [app/testing.py](app/testing.py): `DeterministicTestRunner.run()`
8. [app/repository.py](app/repository.py): `snapshot()` and `merge()`

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `CodeGenerationRequest(...)` in tests | Builds goal, target files, idempotency key, and auto-merge flag. | Tests show the external contract first. |
| 02 | `CodeGenerationReviewService.run()` | Main method; read top to bottom. | This is where the architecture becomes executable. |
| 03 | `evaluate_request()` | Blocks empty goals and forbidden paths. | Unsafe requests stop before repository reads. |
| 04 | `repository.snapshot()` | Loads only explicit target files. | Generation context is bounded and auditable. |
| 05 | `generator.generate()` | Produces inspectable `GeneratedChange` objects. | Generated code is proposed output, not approval. |
| 06 | `reviewer.review()` | Finds unsafe code, missing tests, and security-owner review needs. | Static review runs before tests and merge. |
| 07 | `evaluate_review()` | Converts findings into allow, deny, or review. | Policy owns the decision, not the generator. |
| 08-09 | review-denied or review-required branches | Stops blocker changes or routes warnings to review. | Generated code does not move forward silently. |
| 10 | `review_ready` branch | Returns clean generated code without merge when `auto_merge=false`. | Default mode is pull-request oriented. |
| 12 | `test_runner.run()` | Runs deterministic tests before merge. | Passing static review is not enough. |
| 14 | `repository.merge()` | Writes only reviewed and tested changes. | Merge is the final controlled side effect. |
| 15 | `audit.write()` | Records terminal decision metadata. | Generated-code decisions are traceable. |

## Main Method

Read [CodeGenerationReviewService.run()](app/service.py) in one sitting.

It has seven control gates:

1. **Idempotency gate**: repeated keys return the stored terminal result.
2. **Request policy gate**: forbidden paths stop before repository context.
3. **Static blocker gate**: unsafe generated code is denied before tests.
4. **Review warning gate**: missing tests or security-sensitive files route to review.
5. **Default review gate**: clean generated changes do not merge unless `auto_merge=true`.
6. **Test gate**: generated code must pass tests before merge.
7. **Merge gate**: repository write happens only after review and tests pass.

## Scenario Walkthroughs

### Safe Auto-Merge

Expected result:

- status is `merged`
- static review has no findings
- tests pass
- repository merge count is `1`

Test to read:

- `test_safe_generation_auto_merges_after_review_and_tests()`

### Unsafe Eval

Expected result:

- status is `policy_denied`
- reason includes `unsafe_eval`
- tests do not run
- merge count remains `0`

Test to read:

- `test_unsafe_eval_is_denied_before_tests_or_merge()`

### Missing Test

Expected result:

- status is `needs_review`
- reason includes `missing_test_change`
- repository is not merged

Test to read:

- `test_source_change_without_tests_requires_human_review()`

## Learning Exercises

1. Add dependency-change detection for `requirements.txt` or `pyproject.toml`.
2. Add code-owner rules by path.
3. Add a vulnerability scanner adapter after static review.
4. Add generated diff size limits.
5. Add a pull-request object instead of direct repository merge.
