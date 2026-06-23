# Chapter 25: Governance Pipeline

The Governance Moderation reference implementation is the final reading guide because it brings together the book's governance themes: classification, policy, review, evidence, appeals, and audit. It shows that safety is not one model call. It is a workflow.

This chapter closes the book by reading governance as a pipeline.

## The Naive Approach

The naive way to read the implementation is to start with the classifier.

Let us look at why that is incomplete.

Figure 25-1. The classifier is only the first signal.

```text
classifier.py
      |
      v
policy.py
      |
      v
review.py + audit.py
```

As shown in Figure 25-1:

1. Classification assigns category and severity.
2. Policy maps severity to action.
3. Review handles human work.
4. Audit preserves accountability.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Classifier-owned action | Critical | Readers treat category as final decision | Policy, review, and appeals appear optional |
| Evidence ignored | High | Evidence packets look like response details | Reviewers lack structured basis for decisions |
| Appeals missed | High | Appeal path is separate from moderation | Governance looks one-directional |
| Audit underweighted | High | Audit appears after result construction | Accountability seems like logging |
| Tests skipped | Medium | Behavior seems obvious from examples | Edge cases like escalation and appeal are missed |

Read the pipeline, not the classifier alone.

## Step 1: Read the Data Shapes

Let us start with contracts.

Figure 25-2. Governance objects make the workflow explicit.

```text
ModerationRequest
      |
      v
Classification
      |
      v
PolicyDecision
      |
      v
EvidencePacket
      |
      v
ModerationResult
```

As shown in Figure 25-2:

1. The request names content, user, channel, and tenant.
2. Classification records category and severity.
3. Policy decision records action and reason codes.
4. Evidence and result objects carry review and audit IDs.

Read `app/schemas.py` first.

## Step 2: Read Classification and Policy Together

Let us separate signals from action.

Figure 25-3. Signals flow into policy.

```text
SafetyClassifier
       |
       v
ModerationPolicy
       |
       +--> allow
       +--> review
       +--> block
       +--> escalate
```

As shown in Figure 25-3:

1. The classifier produces risk signals.
2. Policy decides action.
3. Critical content escalates.
4. Medium-risk content routes to review.

This is the governing boundary. The classifier does not own action.

## Step 3: Read Review, Appeals, and Audit

Let us follow what happens after policy.

Figure 25-4. Governance decisions become reviewable records.

```text
Policy action
      |
      +--> evidence packet
      +--> review queue
      +--> appeal path
      +--> audit event
```

As shown in Figure 25-4:

1. Reviewable actions get evidence packets.
2. Review queue items track human work.
3. Appeals create linked review items.
4. Audit records original and appeal decisions.

This is what makes governance operational.

## Production Runtime Flow

Let us walk through the implementation.

1. `ModerationRequest` enters `GovernanceModerationService.moderate()`.
2. `SafetyClassifier.classify()` assigns category, severity, and matched signal.
3. `ModerationPolicy.decide()` maps classification to action.
4. Evidence is created for review, block, or escalation.
5. Review queue receives review or escalation items.
6. `AuditLog.write()` records action and reason codes.
7. `ModerationResult` returns status, classification, decision, evidence, review ID, and audit ID.
8. `appeal()` creates appeal evidence and a new review item.
9. Tests verify allow, review, block, escalate, resolve, and appeal paths.

The pipeline turns model-like signals into accountable governance.

## Key Design Decision: Safety Classifier or Governance Pipeline

Option A: safety classifier

Pros:
- Easy to integrate.
- Fast to demo.
- Useful as one control.

Cons:
- Does not define action policy.
- Does not provide review or appeals.
- Does not preserve complete decision evidence.

Option B: governance pipeline

Pros:
- Classification, policy, review, appeal, and audit are separate.
- Human decisions are first-class.
- Evidence packets support accountability.
- Policy can change independently from classifiers.

Cons:
- More state and queues.
- Requires operations ownership.
- Product teams must design user-visible states.

The reference implementation chooses Option B.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Files to master | `schemas.py`, `classifier.py`, `policy.py`, `service.py`, `review.py`, `audit.py` |
| Main method | `GovernanceModerationService.moderate()` |
| Secondary method | `appeal()` |
| Terminal actions | allow, review, block, escalate |
| Key tests | safe, review, self-harm escalation, block, review resolve, appeal |

The implementation is small, but the governance path is complete.

## The Decision We Almost Got Wrong

The tempting decision was to treat appeal as a support feature outside moderation.

It looked separate from the classifier. The failure would have been accountability. Appeals need the original evidence, action, reason codes, and audit ID.

The non-obvious problem was that appeal is part of the governance lifecycle, not a downstream customer-service task.

The implementation keeps appeal in the same service boundary.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Request schema, classifier boundary, policy    |
|             action ladder, evidence packet, review queue,  |
|             appeal path, audit log                         |
| Defer this: Advanced fairness reports and reviewer tooling |
| Skip this: Classifier score as final governance outcome    |
| Risk accepted: Deterministic classifier in MVP while cloud |
|             guardrail adapters remain optional             |
+------------------------------------------------------------+
```

The reference pipeline teaches the shape before adding scale.

## Reference Code

Start with `examples/governance-moderation/app/service.py`, then read `app/classifier.py`, `app/policy.py`, `app/review.py`, `app/audit.py`, and `tests/test_governance_moderation.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-25`.

## Wrap Up

After this chapter, the system can:

- read the Governance Moderation implementation as a pipeline
- separate classifier signals from policy actions
- preserve evidence for review and appeal
- audit every governance outcome

It still cannot:

- replace the need for domain-specific governance, operations, and legal review in a real organization

That is outside the code. The repository gives the shape. Production teams must own the policies.

Design principle:

Governance is a pipeline of accountable decisions, not a classifier score.
