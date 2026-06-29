# AI Content Moderation Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the AI Content Moderation lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/ai-content-moderation/code-calling-sequence.md) for the numbered runtime flow
- [ContentModerationService.moderate()](app/service.py) as the main code path
- [test_ai_content_moderation.py](tests/test_ai_content_moderation.py) as executable proof of behavior

## How to Use This Guide

Read the moderation path first, then inspect the helper modules behind each gate.

Recommended setup:

1. Open this guide.
2. Open [docs/diagrams/ai-content-moderation/code-calling-sequence.md](../../../../docs/diagrams/ai-content-moderation/code-calling-sequence.md).
3. Open [app/service.py](app/service.py).
4. Search the code for `Sequence 01`, `Gate 0`, `Gate 1`, and so on.
5. After each section, run or inspect the matching test in [tests/test_ai_content_moderation.py](tests/test_ai_content_moderation.py).

## Mental Model

Content moderation is a governance workflow, not just a classifier call.

The classifier detects possible safety categories. Policy decides what the product should do for the channel, severity, and user history. Review queue, quarantine, strikes, appeals, and audit are separate system responsibilities.

Main idea:

```text
Content submission
  -> idempotency check
  -> classifier signals
  -> channel-aware policy
  -> evidence packet
  -> review queue or quarantine
  -> user strikes
  -> audit event
  -> stable result
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_ai_content_moderation.py](tests/test_ai_content_moderation.py) | Executable moderation scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | Request, signal, decision, evidence, review, audit, and result contracts | You want to understand the data moving through the workflow. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/classifier.py](app/classifier.py) | Deterministic safety classifier | You want signal generation behavior. |
| [app/policy.py](app/policy.py) | Channel-aware moderation policy | You want allow, review, block, and escalate rules. |
| [app/review.py](app/review.py) | Review queue and quarantine | You want operational state behavior. |
| [app/reputation.py](app/reputation.py) | Strike accounting | You want repeat-offense behavior. |
| [app/audit.py](app/audit.py) | Content hashing and audit events | You want terminal decision evidence. |

## First Reading Pass

Read these methods in order:

1. [tests/test_ai_content_moderation.py](tests/test_ai_content_moderation.py): scenario setup and expected outcomes
2. [app/schemas.py](app/schemas.py): `ContentModerationRequest`, `ModerationSignal`, and `ModerationResult`
3. [app/service.py](app/service.py): `ContentModerationService.moderate()`
4. [app/classifier.py](app/classifier.py): `DeterministicContentClassifier.classify()`
5. [app/policy.py](app/policy.py): `ContentModerationPolicy.decide()`
6. [app/review.py](app/review.py): `ReviewQueue.add()` and `QuarantineStore.add()`
7. [app/reputation.py](app/reputation.py): `UserStrikeStore.add()`
8. [app/audit.py](app/audit.py): `AuditLog.write()`

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `ContentModerationRequest(...)` in tests | Builds content, channel, user, and idempotency key. | Tests show the external contract first. |
| 02 | `ContentModerationService.moderate()` | Main method; read top to bottom. | This is where moderation becomes executable. |
| 03 | idempotency branch | Replays prior result before side effects. | Prevents duplicate review items, strikes, quarantine writes, and audit events. |
| 04 | `classifier.classify()` | Produces safety signals. | Classification is signal generation, not policy. |
| 05-06 | `policy.decide()` | Maps signals, channel, and prior strikes to an action. | Product policy owns the decision. |
| 07 | `_evidence()` | Creates limited reviewer context. | Reviewers need evidence without duplicating raw content everywhere. |
| 09 | `review_queue.add()` | Routes review and escalation work. | Human review is a designed state. |
| 10 | `quarantine.add()` | Hides blocked or escalated content. | Unsafe content should not remain visible. |
| 11 | `strikes.add()` | Records block/escalation consequences. | Repeat behavior influences future policy. |
| 12 | `audit.write()` | Records terminal decision metadata. | Governance decisions must be traceable. |

## Main Method

Read [ContentModerationService.moderate()](app/service.py) in one sitting.

It has nine control gates:

1. **Idempotency gate**: repeated keys return stored results.
2. **Classification gate**: content becomes safety signals.
3. **Critical severity gate**: self-harm escalates.
4. **High severity gate**: hate or violence blocks.
5. **Strict channel gate**: medium risk can block on protected surfaces.
6. **Repeat-offense gate**: prior strikes upgrade future moderation.
7. **Evidence gate**: review/block/escalate decisions get evidence packets.
8. **Quarantine gate**: block/escalate content is hidden.
9. **Audit gate**: every terminal decision is recorded.

## Learning Exercises

1. Add tenant-specific policy versions.
2. Add language or locale metadata to classifier rules.
3. Add a second-stage model review for borderline scores.
4. Add moderation batch processing.
5. Add reviewer service-level agreement tracking.
