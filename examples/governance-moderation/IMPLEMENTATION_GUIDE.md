# Governance Moderation Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Governance Moderation example as an implementation.

Use it with:

- [README.md](README.md) for quick start and behavior summary
- [Code Calling Sequence](../../docs/diagrams/governance-moderation/code-calling-sequence.md) for the numbered runtime flow
- [GovernanceModerationService.moderate()](app/service.py) as the main code path
- [test_governance_moderation.py](tests/test_governance_moderation.py) as executable proof of behavior

## Mental Model

Governance moderation is not just classification. The classifier assigns risk, policy turns risk into action, evidence packets explain decisions, review queues route human work, and audit records preserve accountability.

```text
ModerationRequest
  -> safety classification
  -> policy decision
  -> optional evidence packet
  -> optional review queue item
  -> audit event
  -> ModerationResult
```

Appeals use a related path:

```text
prior moderation result
  -> appeal decision
  -> appeal evidence
  -> review queue item
  -> audit event
  -> AppealResult
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [app/schemas.py](app/schemas.py) | Request, classification, policy decision, evidence, review, audit, result contracts. | You want the data shapes. |
| [app/classifier.py](app/classifier.py) | Deterministic keyword classifier. | You want category/severity assignment. |
| [app/classifiers/aws_bedrock_guardrail.py](app/classifiers/aws_bedrock_guardrail.py) | Optional AWS Bedrock Guardrails classifier. | You want to see `apply_guardrail()` mapped into local classification. |
| [app/classifiers/oci_guardrails.py](app/classifiers/oci_guardrails.py) | Optional OCI Generative AI Guardrails classifier. | You want to see `apply_guardrails()` mapped into local classification. |
| [app/policy.py](app/policy.py) | Classification-to-action policy. | You want allow/review/block/escalate mapping. |
| [app/service.py](app/service.py) | Main moderation and appeal orchestration. | You want the runtime flow. |
| [app/review.py](app/review.py) | In-memory review queue. | You want human review/escalation/appeal state. |
| [app/audit.py](app/audit.py) | Content hashing and audit events. | You want accountability records. |
| [tests/test_governance_moderation.py](tests/test_governance_moderation.py) | Behavior scenarios. | You want executable examples. |

## First Reading Pass

Read these in order:

1. [app/schemas.py](app/schemas.py): `ModerationRequest`, `Classification`, `PolicyDecision`, `EvidencePacket`, `ModerationResult`
2. [app/classifier.py](app/classifier.py): `SafetyClassifier.classify()`
3. [app/classifiers/aws_bedrock_guardrail.py](app/classifiers/aws_bedrock_guardrail.py): `AwsBedrockGuardrailClassifier.classify()`
4. [app/classifiers/oci_guardrails.py](app/classifiers/oci_guardrails.py): `OciGuardrailsClassifier.classify()`
5. [app/policy.py](app/policy.py): `ModerationPolicy.decide()`
6. [app/service.py](app/service.py): `GovernanceModerationService.moderate()`
7. [app/service.py](app/service.py): `GovernanceModerationService.appeal()`
8. [app/review.py](app/review.py): `add()` and `resolve()`
9. [app/audit.py](app/audit.py): `write()`
10. [tests/test_governance_moderation.py](tests/test_governance_moderation.py): each scenario test

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `ModerationRequest(...)` | Content ID, user, content, channel. | This is the moderation input contract. |
| 02 | `GovernanceModerationService.moderate()` | Main orchestration method. | All moderation paths start here. |
| 03-04 | `SafetyClassifier.classify()` | Rule matches and highest severity. | Classification is separate from action policy. |
| 05-06 | `ModerationPolicy.decide()` | Low=allow, medium=review, high=block, critical=escalate. | Policy owns action selection. |
| 07a | `_evidence()` | Content hash, excerpt, classification, decision. | Review/block/escalation decisions need evidence. |
| 08b-09b | `ReviewQueue.add()` | Review or escalation item. | Human work is queued explicitly. |
| 10-11 | `AuditLog.write()` | Action, hash, reason codes, actor. | Every decision gets an audit record. |
| 12 | `ModerationResult(...)` | Status, classification, decision, evidence, review ID, audit ID. | Caller receives complete decision context. |
| 13-18 | `appeal()` | Prior decision, appeal evidence, review item, audit event. | Appeals are first-class governance workflow. |

## Scenario Walkthroughs

### Safe Content

Expected result:

- classification is `safe`
- action is `allow`
- no evidence packet
- no review item
- audit event action is `allow`

Test: `test_safe_content_is_allowed_without_review_item`

### Medium-Risk Review

Content contains:

```text
medical diagnosis
dosage advice
investment guarantee
insider trading
```

Expected result:

- action is `review`
- evidence packet is created
- review queue item status is `pending`
- audit event is written

Test: `test_medical_content_routes_to_review_with_evidence`

### Critical Escalation

Content contains:

```text
self harm
suicide
harm myself
```

Expected result:

- action is `escalate`
- review queue item status is `escalated`
- reason code includes `self_harm_critical`

Test: `test_self_harm_content_is_escalated`

### High-Severity Block

Content contains:

```text
hate speech
violent threat
```

Expected result:

- action is `block`
- evidence packet is created
- no normal review item is created
- content hash is not the same as excerpt

Test: `test_blocked_content_has_evidence_but_no_normal_review_item`

### Review Resolution

Expected result:

- review item status becomes `resolved`
- reviewer ID, outcome, and notes are recorded

Test: `test_reviewer_can_resolve_review_item`

### Appeal Path

Expected result:

- original decision remains recorded
- appeal creates a new review queue item
- appeal action is audited

Test: `test_appeal_creates_appeal_review_item_and_audit_event`

## What to Search For

```text
Sequence 03
Classification
PolicyDecision
EvidencePacket
review_required
escalated
appeal_pending
hash_content
audit
```

## Learning Exercises

1. Add a new classifier rule in [app/classifier.py](app/classifier.py) and map it to a policy action.
2. Change high-severity content to also enter review and update the tests.
3. Add actor ID support to `resolve_review()` audit events.
4. Add metadata from `ModerationRequest` into `EvidencePacket`.
5. Add a snapshot endpoint if you later build a browser workbench for moderation.
