# BP-37 AI-powered Live Streaming Content Moderation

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
| ID | BP-37 |
| Area | Governance |
| Difficulty | Hard |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

Live streaming content moderation detects risky content while a stream is still being broadcast. The architecture must choose real-time actions, preserve evidence, route interventions to review, track repeat violations, and audit every decision.

Core principle:

> Live moderation needs immediate action and reviewable evidence at the same time.

## Core Requirements

- Accept live stream segments with transcript and frame evidence.
- Classify text and visual signals.
- Choose continue, warn, blur, mute, remove, or terminate actions.
- Escalate repeat violations through creator strike history.
- Route intervention actions to human review.
- Prevent duplicate segment events from duplicating strikes or audit events.
- Audit segment ID, action, signal reasons, and review ID.
- Support channel-specific policy for stricter surfaces.

## Logical Architecture

[Logical architecture diagram](../diagrams/live-streaming-content-moderation/logical.md)

```text
Stream segment
  -> text and frame classification
  -> live action policy
  -> stream action
  -> review if intervention
  -> creator strike update
  -> audit
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/live-streaming-content-moderation/runtime-sequence.md)

1. Stream ingest submits a segment.
2. Service checks idempotency.
3. Classifier detects text and frame signals.
4. Strike store loads creator history.
5. Policy chooses real-time action.
6. Intervention actions create review packets.
7. Risky actions update creator strikes.
8. Audit records action and reason codes.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Duplicate segment | Return prior action with replay flag |
| Safe segment | Continue stream |
| Low-risk spam | Warn creator |
| Medium visual risk | Blur segment and review |
| High-risk content | Remove segment and review |
| Critical content | Terminate stream and review |
| Repeated risk | Terminate stream |

## Security and Governance

- Version classifier and policy configuration.
- Preserve evidence spans and frame offsets for review.
- Keep channel and jurisdiction policy explicit.
- Protect viewer and creator privacy in evidence packets.
- Track reviewer decisions and appeal outcomes.
- Monitor false positives, false negatives, action rates, and review backlog.

## Reference Implementation Shape

The runnable reference lab lives in [examples/governance-moderation/labs/bp-37-live-streaming-content-moderation](../../examples/governance-moderation/labs/bp-37-live-streaming-content-moderation/).

```text
examples/governance-moderation/labs/bp-37-live-streaming-content-moderation/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    classifier.py
    policy.py
    reputation.py
    review.py
    audit.py
  tests/
    test_live_streaming_content_moderation.py
```

## Related Material

- [Live Streaming Content Moderation Lab](../../examples/governance-moderation/labs/bp-37-live-streaming-content-moderation/)
- [Live Streaming Content Moderation Diagram Package](../diagrams/live-streaming-content-moderation/)
- [Governance Moderation Example](../../examples/governance-moderation/)
