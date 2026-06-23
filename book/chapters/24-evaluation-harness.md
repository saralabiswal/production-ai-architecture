# Chapter 24: Evaluation Harness

The Evaluation Harness reference implementation is the quality-control backbone of the repository. It is deliberately simple. It treats the candidate system as a black box, runs golden cases, applies deterministic checks, records reason codes, and decides whether the candidate passes release gates.

This chapter is a reading guide for assurance as code.

## The Naive Approach

The naive way to evaluate is to read outputs manually.

Let us compare that to the harness.

Figure 24-1. Manual review does not produce release gates.

```text
Candidate output
       |
       v
Human reads examples
       |
       v
Ship or edit prompt
```

As shown in Figure 24-1:

1. Reviewers inspect a few outputs.
2. Results are subjective.
3. Failures are not reason-coded.
4. Release gates are not repeatable.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Policy regressions missed | Critical | Forbidden content checks are manual | Unsafe output can ship |
| Citation failures missed | High | Review focuses on answer fluency | Grounded workflows lose source discipline |
| No repeatable gate | High | Review is not encoded as metrics | Regressions depend on reviewer memory |
| Judge overtrust | Medium | Model judge output is accepted without deterministic checks | Evaluation becomes another ungoverned model call |
| Poor debugging | Medium | Failures lack reason codes | Teams cannot quickly fix regressions |

The harness turns evaluation into a data path.

## Step 1: Read the Schemas

Let us start with the evaluation contracts.

Figure 24-2. Cases, outputs, and reports are typed.

```text
EvaluationCase
      |
      v
CandidateOutput
      |
      v
CaseResult
      |
      v
EvaluationReport
```

As shown in Figure 24-2:

1. A case defines input and expectations.
2. The candidate returns text and citations.
3. Case results record checks, score, and reason codes.
4. Reports aggregate metrics and gate status.

Read `app/schemas.py` first.

## Step 2: Read Deterministic Checks

Let us inspect the pass/fail mechanics.

Figure 24-3. Checks evaluate specific quality properties.

```text
CandidateOutput
      |
      +--> expected terms
      +--> citations
      +--> groundedness
      +--> forbidden terms
      |
      v
Reason codes
```

As shown in Figure 24-3:

1. Required terms check expected content.
2. Citation checks verify source IDs.
3. Groundedness checks compare output to source text.
4. Forbidden terms count policy violations.

These checks are intentionally transparent.

## Step 3: Read Gate Logic

Let us connect cases to release decisions.

Figure 24-4. Aggregate metrics decide the gate.

```text
Case results
     |
     v
Pass rate + groundedness + policy violations
     |
     v
Gate passed or failed
```

As shown in Figure 24-4:

1. The harness aggregates per-case results.
2. Gate thresholds define acceptable behavior.
3. The report names the candidate and run ID.
4. Tests prove passing and failing scenarios.

The harness is not a dashboard. It is a release decision engine.

## Production Runtime Flow

Let us walk through the implementation.

1. `EvaluationCase` objects define inputs and expectations.
2. `EvaluationHarness.evaluate()` receives a candidate function.
3. `_evaluate_case()` runs each case.
4. The judge adapter boundary runs, with `NoopJudge` by default.
5. Deterministic checks evaluate expected terms, citations, groundedness, and forbidden terms.
6. `CaseResult` records checks, reason codes, score, and output.
7. Aggregate metrics compute pass rate, groundedness rate, and policy violations.
8. Gate logic compares metrics with `GateConfig`.
9. `EvaluationReport` returns the release decision.

The candidate can be a prompt, retriever, gateway route, full app, or mock.

## Key Design Decision: Judge First or Checks First

Option A: model judge first

Pros:
- Handles nuance.
- Scales beyond exact checks.
- Useful for qualitative scoring.

Cons:
- Judge behavior can drift.
- Citations and forbidden terms are better checked deterministically.
- Calibration requires human labels.

Option B: deterministic checks first, judge as metadata

Pros:
- Fast and repeatable.
- Easy to debug.
- Catches concrete regressions.
- Judges can be added without replacing checks.

Cons:
- Cannot capture every nuance.
- Requires careful golden case design.
- Needs ongoing case maintenance.

The reference harness chooses Option B.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Files to master | `schemas.py`, `checks.py`, `service.py`, `judge.py` |
| Main method | `EvaluationHarness.evaluate()` |
| Main checks | expected terms, citations, groundedness, forbidden terms |
| Gate metrics | pass rate, groundedness rate, policy violations |
| Key tests | passing case, missing citation, ungrounded, forbidden term, gate failure |

The harness is small because the checks are explicit.

## The Decision We Almost Got Wrong

The tempting decision was to make the judge adapter mandatory.

It looked future-proof. The failure would have been operational: every evaluation run would require a model call before the deterministic checks proved their value.

The non-obvious problem was that the harness needs to teach the mechanics first.

The implementation keeps `NoopJudge` as the default and makes deterministic checks the core path.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Golden case schema, candidate output schema,   |
|             deterministic checks, reason codes, aggregate  |
|             metrics, release gate report                   |
| Defer this: Calibrated judge adapters and labeling UI      |
| Skip this: Judge-only release gates                        |
| Risk accepted: Early checks are narrow but repeatable      |
+------------------------------------------------------------+
```

The reference harness makes evaluation inspectable.

## Reference Code

Start with `examples/evaluation-harness/app/service.py`, then read `examples/evaluation-harness/app/checks.py`, `app/judge.py`, and `tests/test_evaluation_harness.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-24`.

## Wrap Up

After this chapter, the system can:

- read the Evaluation Harness by case flow
- understand deterministic checks and reason codes
- use aggregate metrics as release gates
- add judges without making them the authority

It still cannot:

- walk through the governance pipeline that turns classifier signals into reviewable actions

That is the job of the final chapter.

Design principle:

Evaluation becomes reliable when checks, metrics, and gates are explicit.
