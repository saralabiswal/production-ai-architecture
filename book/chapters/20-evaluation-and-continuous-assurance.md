# Chapter 20: Evaluation and Continuous Assurance

A support assistant passes manual testing before launch. Three weeks later, a prompt change improves tone and quietly breaks citation behavior. Answers still sound good. They stop citing the required policy article. No alert fires because nobody measures citation correctness after release.

The regression was not hidden by the model. It was hidden by the absence of assurance.

Evaluation is the control system that keeps AI behavior from drifting silently. It belongs in release gates and production monitoring, not only pre-launch review.

## The Naive Approach

The naive evaluation process is manual spot checking.

Let us look at it.

Figure 20-1. The naive process checks examples before release.

```text
Prompt or model change
        |
        v
Manual test examples
        |
        v
Release
```

As shown in Figure 20-1:

1. A small set of examples is tested manually.
2. Reviewers judge whether answers look good.
3. The change ships.
4. Production drift is noticed by users or support teams.

This is better than no testing. It is not continuous assurance.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Silent policy regression | Critical | Safety and citation checks are not automated | Disallowed output can ship without detection |
| Ungrounded answers missed | High | Manual review focuses on fluency | Unsupported claims reach users |
| Release gates absent | High | Metrics do not block deployment | Known regressions become production behavior |
| No route comparison | Medium | Models and prompts are not evaluated side by side | Teams cannot explain quality changes |
| Weak production sampling | Medium | Runtime outputs are not sampled or labeled | Drift is found after complaints |
| Uncalibrated judges | Medium | Model judges are trusted without validation | Evaluation can become another ungoverned model call |

The naive process sees examples. Assurance measures behavior over time.

## Step 1: Build Golden Cases and Deterministic Checks

Let us start with repeatable cases.

Figure 20-2. Golden cases turn behavior into testable outputs.

```text
Golden case
    |
    v
Candidate system
    |
    v
Deterministic checks
    |
    v
Case result
```

As shown in Figure 20-2:

1. Golden cases define input, expected terms, citations, source text, and forbidden terms.
2. The candidate system returns a typed output.
3. Deterministic checks evaluate expected content, citations, groundedness, and policy.
4. Case results include scores and reason codes.

Deterministic checks are not enough for every behavior. They are enough to catch many regressions cheaply.

## Step 2: Add Release Gates

Let us convert metrics into deploy decisions.

Figure 20-3. Evaluation reports become release gates.

```text
Case results
    |
    v
Aggregate metrics
    |
    v
Gate thresholds
    |
    +--> pass
    +--> block
```

As shown in Figure 20-3:

1. Pass rate, groundedness, citation accuracy, policy violations, latency, and cost are aggregated.
2. Gate thresholds define acceptable release behavior.
3. Failed gates block deployment.
4. Reports show which cases and checks failed.

This makes quality a release contract.

## Step 3: Add Production Sampling and Calibration

Let us extend assurance after release.

Figure 20-4. Production samples feed continuous evaluation.

```text
Production responses
        |
        v
Sampling
        |
        v
Human labels or judge checks
        |
        v
Drift report
```

As shown in Figure 20-4:

1. Eligible responses are sampled by route, tenant, risk, and workflow.
2. Human labels or calibrated judges evaluate selected outputs.
3. Metrics are tracked over time.
4. Drift triggers investigation, rollback, or policy review.

Model judges can help, but they must be calibrated against human labels and deterministic checks.

## Production Runtime Flow

Let us walk through continuous assurance.

1. A candidate model, prompt, route, retriever, or policy change is prepared.
2. The evaluation harness runs golden cases against the candidate.
3. Deterministic checks evaluate terms, citations, groundedness, forbidden content, and schema.
4. Optional judges or human labels add richer assessments.
5. Aggregate metrics are compared against release gates.
6. Passing candidates may deploy. Failing candidates are blocked.
7. Production responses are sampled by route and risk.
8. Samples feed human review, calibrated judges, and drift dashboards.
9. Incidents and reviewer overrides create new golden cases.

Assurance is a loop, not a test file.

## Key Design Decision: Pre-Release Testing or Continuous Assurance

Option A: pre-release testing only

Pros:
- Easier to start.
- Cheaper to operate.
- Useful for obvious regressions.

Cons:
- Production drift is invisible.
- Route and data changes can break behavior after release.
- User complaints become the monitoring system.

Option B: continuous assurance

Pros:
- Release gates catch known regressions.
- Sampling detects runtime drift.
- Reviewer outcomes improve golden sets.
- Quality, safety, latency, and cost are monitored together.

Cons:
- Requires case management and labeling operations.
- Judges need calibration.
- Metrics need owners and escalation paths.

Production AI needs Option B. Models, prompts, indexes, and policies all change.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Golden cases | 500 to 2,000 per major system |
| Release gate runtime | under 20 minutes for normal CI |
| Production sample rate | 1 to 3 percent for normal routes |
| Regulated sample rate | 5 to 10 percent plus review outcomes |
| Human label budget | 200 to 1,000 cases per week |
| Gate metrics | pass rate, groundedness, citations, policy violations |
| Drift alert | statistically significant drop by route or cohort |

The harness does not need to be perfect. It needs to be repeatable, versioned, and tied to release decisions.

## The Decision We Almost Got Wrong

The tempting decision was to use an LLM judge as the main gate.

It looked scalable. The judge could evaluate nuance. The failure appeared when the judge preferred fluent answers that lacked required citations.

The non-obvious problem was that judges are models too. They need calibration and should not replace deterministic checks for things the system can verify.

We changed the design by making deterministic checks the first gate and using judges as additional metadata.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Golden cases, deterministic checks for terms,  |
|             citations, groundedness, policy violations,    |
|             release gate report, production sample stream  |
| Defer this: Calibrated model judges and full labeling ops  |
| Skip this: Judge-only evaluation with no deterministic     |
|             checks                                         |
| Risk accepted: Early golden set is incomplete but grows    |
|             from incidents and reviewer feedback           |
+------------------------------------------------------------+
```

The minimum viable version makes regressions visible.

## Reference Code

Start with `examples/evaluation-harness/app/service.py`, then read `examples/evaluation-harness/app/checks.py` and `examples/evaluation-harness/tests/test_evaluation_harness.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-20`.

## Wrap Up

After this chapter, the system can:

- run golden cases against candidate AI behavior
- gate releases on groundedness, citations, policy, and pass rate
- sample production outputs for drift
- use judges carefully without replacing deterministic checks

It still cannot:

- walk through each reference implementation in code-reading detail

That is the job of Part VI.

Design principle:

AI quality is a continuous control loop, not a pre-release checklist.
