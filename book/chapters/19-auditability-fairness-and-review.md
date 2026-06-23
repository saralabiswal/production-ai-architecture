# Chapter 19: Auditability, Fairness, and Review

A hiring platform uses AI to screen applicants. The model never sees protected attributes because the system redacts them. The first audit still fails. The company can show individual decisions, but it cannot show whether protected groups moved through the funnel at different rates because review outcomes and reason codes were not aggregated consistently.

Avoiding protected attributes is not enough. The system must be auditable and measurable.

Regulated AI needs review queues, reason codes, evidence packets, appeal paths, and fairness monitoring. These are not add-ons. They are production controls.

## The Naive Approach

The naive design logs the final decision.

Let us look at it.

Figure 19-1. The naive audit records only the outcome.

```text
AI workflow
    |
    v
Decision
    |
    v
Log entry
```

As shown in Figure 19-1:

1. The workflow returns a decision.
2. The system logs status and timestamp.
3. Evidence and reason codes are incomplete.
4. Review and appeal data live elsewhere.

This can support debugging. It cannot support governance.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Unreconstructable decision | Critical | Audit lacks evidence, policy, model, and reviewer state | External review cannot prove why the decision happened |
| Fairness blind spot | Critical | Outcomes are not aggregated by relevant cohorts | Adverse impact can persist unnoticed |
| Weak appeal path | High | Appeals are not linked to original evidence | Users cannot challenge decisions meaningfully |
| Review queue drift | High | Reviewer decisions lack reason-code discipline | Similar cases receive inconsistent outcomes |
| Missing override tracking | Medium | Human changes are not captured as structured data | Policy tuning loses the most valuable feedback |
| Audit payload overcollection | Medium | Raw sensitive content is logged unnecessarily | Privacy risk grows with every audit event |

The naive log answers "what happened?" Production audit must answer "why, under which policy, from which evidence, and who reviewed it?"

## Step 1: Define Reason Codes and Evidence Packets

Let us make decisions explainable as data.

Figure 19-2. Reason codes and evidence packets make review structured.

```text
Decision
   |
   v
Reason codes
   |
   v
Evidence packet
   |
   v
Audit event
```

As shown in Figure 19-2:

1. Reason codes are stable machine-readable explanations.
2. Evidence packets contain only necessary source evidence.
3. Audit events link request, policy, model, evidence, and status.
4. Sensitive raw content is minimized.

Dynamic pricing needs margin and fairness reasons. Resume screening needs criteria and redaction status. Moderation needs evidence spans and appeal state.

## Step 2: Build Review and Appeal as Workflows

Let us make human judgment traceable.

Figure 19-3. Review and appeal are workflow states.

```text
Needs review
     |
     v
Reviewer decision
     |
     v
Appeal if challenged
     |
     v
Final audit record
```

As shown in Figure 19-3:

1. Review items include evidence, reason codes, and policy version.
2. Reviewers record outcomes and notes in structured fields.
3. Appeals link to original decisions.
4. Audit preserves both original and appeal outcomes.

Review is not a queue of screenshots. It is a governed workflow.

## Step 3: Monitor Fairness and Quality Continuously

Let us turn audit into monitoring.

Figure 19-4. Audit feeds fairness and quality reports.

```text
Audit events
     |
     v
Outcome aggregation
     |
     v
Fairness and quality metrics
     |
     v
Policy review
```

As shown in Figure 19-4:

1. Outcomes are aggregated by approved cohorts and segments.
2. Review overrides reveal where automation is weak.
3. Appeals show where users experience harm.
4. Policy owners tune thresholds with evidence.

Fairness monitoring must be designed carefully. The system should measure what policy and law allow, and it should not expose protected data to scorers that should not see it.

## Production Runtime Flow

Let us walk through a governed review path.

1. The workflow produces a proposed decision with evidence and reason codes.
2. Policy decides whether the result can complete or must route to review.
3. A review packet is created with minimal necessary evidence.
4. A reviewer records approve, deny, override, escalate, or request-more-evidence.
5. The final decision links to the original automated result.
6. Appeals create a separate review item linked to the original case.
7. Audit records request, evidence, policy version, model version, reviewer action, appeal state, and terminal status.
8. Aggregation jobs compute fairness, override, appeal, and quality metrics.

The governance system makes decisions inspectable at both case and population level.

## Key Design Decision: Explain Individual Cases or Monitor Systems

Option A: case-level explanations only

Pros:
- Easier to build.
- Helps support and reviewers.
- Reduces data aggregation complexity.

Cons:
- Cannot detect population-level unfairness.
- Review drift remains invisible.
- Policy owners tune from anecdotes.

Option B: case audit plus aggregate fairness monitoring

Pros:
- Supports investigations and external review.
- Detects adverse impact and review inconsistency.
- Turns overrides and appeals into improvement data.
- Makes policy changes measurable.

Cons:
- Requires careful privacy and data governance.
- Cohort definitions must be reviewed.
- Metrics need operational owners.

Regulated AI needs both. Case audit and population monitoring answer different questions.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Reviewed decisions | 20,000 per day across workflows |
| Appeal rate | 0.5 to 2 percent by domain |
| Reviewer override rate | 3 to 8 percent |
| Reason-code vocabulary | 50 to 150 stable codes |
| Audit retention | 7 years for regulated decisions |
| Fairness reporting | daily for high-volume workflows |
| Review SLA | under 24 hours standard, under 15 minutes urgent |

The review queue is an operational system. Understaffing it is an architecture failure.

## The Decision We Almost Got Wrong

The tempting decision was to store free-text reviewer notes as the main review outcome.

It looked flexible. Reviewers could explain nuance. The failure appeared in fairness analysis. Free-text notes could not reliably answer how often each reason caused denial or override.

The non-obvious problem was that governance needs structured reasons first and narrative notes second.

We changed the design by requiring stable reason codes and adding optional notes after the structured outcome.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Reason-code schema, evidence packets, review   |
|             queue, appeal linkage, audit event schema,     |
|             basic override and appeal metrics              |
| Defer this: Advanced fairness dashboards and automated     |
|             remediation recommendations                    |
| Skip this: Free-text-only review records                   |
| Risk accepted: Initial fairness metrics are limited but    |
|             consistently captured                          |
+------------------------------------------------------------+
```

The minimum viable version makes governance data usable.

## Reference Code

Start with `examples/governance-moderation/labs/07-32-dynamic-pricing-engine/app/service.py` and `examples/governance-moderation/labs/07-33-resume-screening/app/service.py`. Then compare moderation, medical, and live-streaming review paths.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-19`.

## Wrap Up

After this chapter, the system can:

- produce audit records that reconstruct decisions
- route review and appeal as structured workflows
- aggregate outcomes for fairness and quality monitoring
- use reviewer overrides as policy feedback

It still cannot:

- continuously test model, route, and policy behavior before and after release
- operate evaluation as a platform capability

That is the job of the next chapter.

Design principle:

Governance requires case-level evidence and population-level measurement.
