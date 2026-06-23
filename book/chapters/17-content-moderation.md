# Chapter 17: Content Moderation

A live-streaming platform adds AI moderation after a creator broadcasts harmful content for six minutes before a human reviewer sees the report. The first AI version detects risky text. Then a second incident happens in video frames with no transcript. The classifier sees nothing. The stream continues.

The platform did not need only a better classifier. It needed a moderation system.

Moderation is policy enforcement under time pressure. The classifier produces signals. Policy chooses the action. Review preserves evidence. Reputation changes escalation. Audit records why the platform acted.

## The Naive Approach

The naive design calls a classifier and trusts the score.

Let us look at it.

Figure 17-1. The naive moderation design treats classification as action.

```text
Content
   |
   v
Classifier
   |
   v
Score
   |
   v
Allow or block
```

As shown in Figure 17-1:

1. Content is classified.
2. A score maps directly to allow or block.
3. Review and escalation are not first-class states.
4. Audit captures little beyond the score.

This is enough for low-volume experiments. It fails for real product surfaces.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Critical harm delayed | Critical | Classifier score does not encode escalation policy | Harmful live content can remain visible too long |
| No review evidence | Critical | Evidence spans, frames, and reason codes are not preserved | Appeals and investigations cannot reconstruct the decision |
| One action ladder for every channel | High | Channel policy is not separated from classification | Strict and permissive surfaces behave incorrectly |
| Repeat behavior ignored | High | Creator history is not part of policy | Repeated violations receive first-time treatment |
| Duplicate enforcement | Medium | Segment idempotency is missing | Retries can duplicate strikes or review packets |
| Weak quality monitoring | Medium | False positives and false negatives are not tracked | Policy tuning becomes anecdotal |

The naive design is useful to prove detection. Production moderation needs action governance.

## Step 1: Separate Signals from Policy

Let us split classification from action.

Figure 17-2. Classification produces signals; policy chooses actions.

```text
Content
   |
   v
Signals
   |
   v
Channel policy
   |
   +--> allow
   +--> review
   +--> block
   +--> escalate
```

As shown in Figure 17-2:

1. The classifier returns category, severity, score, and evidence.
2. Policy applies channel, tenant, region, and audience rules.
3. The action ladder returns allow, review, block, or escalate.
4. Reason codes explain the decision.

This separation lets policy change without retraining a classifier.

## Step 2: Add Evidence, Review, and Reputation

Let us make intervention reviewable.

Figure 17-3. Interventions create evidence and update history.

```text
Policy action
      |
      v
Evidence packet
      |
      +--> review queue
      +--> strike history
      +--> audit
```

As shown in Figure 17-3:

1. Review packets include text spans, frame offsets, and signal reasons.
2. Review queues handle borderline, blocked, and escalated content.
3. Reputation or strike history changes future escalation.
4. Audit records action, evidence, policy version, and review ID.

Live moderation adds time pressure. The system may warn, blur, mute, remove, or terminate while preserving evidence for later review.

## Production Runtime Flow

Let us walk through a moderation request.

1. Product or stream ingest submits content with tenant, user, channel, content ID, and idempotency key.
2. The service checks for a duplicate terminal result.
3. Text, image, or frame classifiers return safety signals.
4. Reputation or strike history is loaded.
5. Channel policy maps signals and history to an action.
6. Interventions create evidence packets and review items.
7. Block, remove, terminate, or strike side effects execute idempotently.
8. Audit records action, reason codes, evidence references, policy version, and trace ID.
9. Metrics track false positives, false negatives, review backlog, and appeal outcomes.

The classifier is one input to a governed workflow.

## Key Design Decision: Classifier Score or Action Ladder

Option A: classifier score drives action

Pros:
- Fast to implement.
- Easy to tune thresholds.
- Simple API shape.

Cons:
- Channel-specific policy is hard to express.
- Repeat behavior and review rules are bolted on later.
- Appeals lack evidence context.
- Critical harm handling is too generic.

Option B: classifier signals feed an action ladder

Pros:
- Policy owns action selection.
- Review and appeals become normal workflow states.
- Reputation and channel rules fit naturally.
- Audit can explain decisions.

Cons:
- Requires more data models and queues.
- Policy tuning needs operations support.
- Product teams must design visible intervention states.

Production moderation should use an action ladder. Scores are evidence, not outcomes.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Text moderation | 500 events per second peak |
| Live segments | 50 segments per second peak |
| Critical action target | under 2 seconds from segment receipt |
| Review route | 3 percent of events |
| Appeal rate | 0.5 percent of enforced actions |
| Audit retention | 2 to 7 years depending on policy |
| False-positive review | sampled daily by channel and category |

The system must optimize for both speed and evidence. Live action without review evidence creates a second incident.

## The Decision We Almost Got Wrong

The tempting decision was to use one global threshold for every channel.

It looked correct because it made moderation consistent. The failure appeared when a live channel and a private community channel needed different intervention speeds. One needed immediate blur. The other needed review first.

The non-obvious problem was that consistency means consistent policy application, not identical thresholds.

We changed the design by making channel policy explicit and versioned.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Classifier signals, channel policy, action     |
|             ladder, evidence packets, review queue,        |
|             idempotent strikes, audit events               |
| Defer this: Advanced appeal analytics and active-learning  |
|             policy tuning                                  |
| Skip this: Score-only moderation for live or high-risk     |
|             surfaces                                       |
| Risk accepted: Borderline cases route to review            |
+------------------------------------------------------------+
```

The minimum viable version makes action accountable.

## Reference Code

Start with `examples/governance-moderation/labs/07-05-ai-content-moderation/app/service.py`. Then read `examples/governance-moderation/labs/07-37-live-streaming-content-moderation/app/service.py` for live segment action, reputation, review, and audit.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-17`.

## Wrap Up

After this chapter, the system can:

- separate classifier signals from policy actions
- route content through allow, review, block, and escalation states
- preserve evidence for review and appeal
- use reputation history without duplicating enforcement

It still cannot:

- handle medical, legal, financial, and hiring decisions where the model must never be final authority
- design fairness, appeal, and continuous assurance across regulated workflows

Those are the jobs of the next three chapters.

Design principle:

Moderation is not classification. It is governed action with reviewable evidence.
