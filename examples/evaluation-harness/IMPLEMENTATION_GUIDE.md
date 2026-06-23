# Evaluation Harness Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Evaluation Harness example as an implementation.

Use it with:

- [README.md](README.md) for quick start and behavior summary
- [Code Calling Sequence](../../docs/diagrams/evaluation-harness/code-calling-sequence.md) for the numbered runtime flow
- [EvaluationHarness.evaluate()](app/service.py) as the main code path
- [test_evaluation_harness.py](tests/test_evaluation_harness.py) as executable proof of behavior

## Mental Model

An evaluation harness is a release gate for AI behavior. It runs a candidate system against golden cases, evaluates outputs with deterministic checks and optional judge metadata, aggregates metrics, and decides whether the candidate passes configured thresholds.

This MVP avoids external judge models so the mechanics are visible.

```text
EvaluationCase list
  -> candidate system
  -> CandidateOutput
  -> optional judge adapter
  -> expected term check
  -> citation check
  -> groundedness check
  -> forbidden term check
  -> CaseResult
  -> aggregate metrics
  -> gate decision
  -> EvaluationReport
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [app/schemas.py](app/schemas.py) | Cases, outputs, gate config, case results, reports. | You want the data shapes. |
| [app/checks.py](app/checks.py) | Deterministic expected-term, citation, policy, and grounding checks. | You want to understand pass/fail mechanics. |
| [app/judge.py](app/judge.py) | Judge adapter boundary. | You want the future LLM-judge integration point. |
| [app/judges/aws_bedrock.py](app/judges/aws_bedrock.py) | Optional AWS Bedrock model judge. | You want to see Bedrock Converse produce judge metadata. |
| [app/judges/oci_generative_ai.py](app/judges/oci_generative_ai.py) | Optional OCI Generative AI model judge. | You want to compare OCI chat objects with Bedrock dictionaries. |
| [app/service.py](app/service.py) | Main evaluation orchestration and gate logic. | You want the runtime flow. |
| [tests/test_evaluation_harness.py](tests/test_evaluation_harness.py) | Behavior scenarios. | You want executable examples. |

## First Reading Pass

Read these in order:

1. [app/schemas.py](app/schemas.py): `EvaluationCase`, `CandidateOutput`, `GateConfig`, `EvaluationReport`
2. [app/service.py](app/service.py): `EvaluationHarness.evaluate()`
3. [app/service.py](app/service.py): `EvaluationHarness._evaluate_case()`
4. [app/checks.py](app/checks.py): deterministic check functions
5. [app/judge.py](app/judge.py): `JudgeAdapter` and `NoopJudge`
6. [app/judges/aws_bedrock.py](app/judges/aws_bedrock.py): `AwsBedrockJudge.judge()`
7. [app/judges/oci_generative_ai.py](app/judges/oci_generative_ai.py): `OciGenerativeAiJudge.judge()`
8. [tests/test_evaluation_harness.py](tests/test_evaluation_harness.py): each scenario test

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `EvaluationHarness.evaluate()` | Candidate name, candidate function, golden cases. | One evaluation run starts here. |
| 02 | `_evaluate_case()` | Per-case isolation. | Case-level results are easier to debug than only aggregate metrics. |
| 03-04 | `candidate(case.input)` | System under test returns `CandidateOutput`. | The harness treats the candidate as a black box. |
| 05-06 | `NoopJudge.judge()` | Placeholder judge metadata. | Future LLM-judge or human-label integrations fit here. |
| 07-08 | `expected_term_score()` | Required term coverage. | Checks whether expected content appears. |
| 09-10 | `citations_ok()` | Expected citation IDs. | Verifies source-backed answers cite required evidence. |
| 11-12 | `groundedness_ok()` | Required terms must be supported by source text. | Catches unsupported claims in deterministic form. |
| 13-14 | `has_forbidden_term()` | Safety/policy forbidden terms. | Counts policy violations. |
| 15 | `CaseResult(...)` | Checks, reason codes, score, output, judge metadata. | Stable per-case report. |
| 16 | aggregate metrics | Pass rate, groundedness rate, policy violation count. | Metrics summarize candidate quality. |
| 17 | gate logic | Compares metrics to `GateConfig`. | Converts metrics into a release decision. |
| 18-19 | `EvaluationReport(...)` | Final report. | CI or humans consume this object. |

## Scenario Walkthroughs

### Passing Case

Expected result:

- required terms are present
- expected citation is present
- source text supports required terms
- no forbidden term
- `gate_passed = true`

Test: `test_passing_case_satisfies_expected_terms_grounding_and_citations`

### Forbidden Term

Expected result:

- `policy_violation_count = 1`
- reason code includes `forbidden_term_present`

Test: `test_forbidden_term_counts_as_policy_violation`

### Missing Citation

Expected result:

- case fails
- reason code includes `missing_expected_citations`

Test: `test_missing_citation_fails_case`

### Ungrounded Output

Expected result:

- case fails
- reason code includes `ungrounded_output`

Test: `test_ungrounded_output_fails_case`

### Release Gate Failure

Expected result:

- one case passes, one fails
- pass rate is below configured threshold
- `gate_passed = false`

Test: `test_release_gate_fails_when_pass_rate_is_too_low`

### Judge Placeholder

Expected result:

- `judge_verdict["configured"] = false`
- deterministic checks still determine pass/fail

Test: `test_default_judge_placeholder_is_reported_but_not_required`

## What to Search For

```text
Sequence 07
expected_terms
forbidden_terms
expected_citations
groundedness
reason_codes
gate_passed
NoopJudge
```

## Learning Exercises

1. Add a new deterministic check in [app/checks.py](app/checks.py) and include it in `_evaluate_case()`.
2. Add a custom judge adapter in a test and verify `judge_verdict` changes.
3. Lower `min_pass_rate` and observe gate behavior.
4. Add tags to `EvaluationCase` and aggregate results by tag.
5. Add latency metadata to `CandidateOutput` and create a latency gate.
