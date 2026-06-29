# BP-29 AI Notification System That Prioritizes Instead of Broadcasting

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
| ID | BP-29 |
| Area | AI System Design |
| Difficulty | Medium |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

A priority notification system reduces noise by deciding which events need immediate delivery, which belong in a digest, and which should be suppressed. It combines user preferences, deduplication, event severity, priority signals, quiet hours, delivery routing, and audit.

Core principle:

> The system should explain why an event was delivered, digested, or suppressed.

## Core Requirements

- Accept normalized notification events with user, tenant, source, severity, and idempotency key.
- Load user notification preferences.
- Suppress muted event types.
- Deduplicate repeated source events.
- Score priority from severity, keywords, and event type.
- Route to immediate delivery, digest, or suppression.
- Respect quiet hours.
- Audit decision and reason codes.
- Replay duplicate events without duplicate audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/priority-notification-system/logical.md)

```text
Notification event
  -> User preferences
  -> Muted type policy
  -> Deduplication
  -> Priority scoring
  -> Deliver/digest/suppress routing
  -> Audit
  -> Notification decision
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/priority-notification-system/runtime-sequence.md)

1. Event source submits a notification event.
2. Service checks idempotency key.
3. Preference repository loads user settings.
4. Muted event types are suppressed.
5. Dedupe store suppresses repeated source events.
6. Scorer computes priority.
7. Router chooses delivery, digest, or suppression.
8. Audit records decision and reason codes.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Muted event type | Return suppressed |
| Duplicate source | Return suppressed |
| Low priority | Return suppress |
| Medium priority | Return digest |
| High priority during quiet hours | Return digest |
| High priority outside quiet hours | Return deliver |
| Duplicate idempotency key | Return prior decision without duplicate audit |

## Security and Governance

- Keep event source IDs and decision reasons auditable.
- Respect user preferences and quiet-hour controls.
- Define emergency override policies separately.
- Avoid notifying sensitive content through channels that are not approved.
- Track missed-critical and user fatigue metrics.

## Reference Implementation Shape

The runnable reference lab lives in [examples/agent-workflow/labs/bp-29-priority-notification-system](../../examples/agent-workflow/labs/bp-29-priority-notification-system/).

```text
examples/agent-workflow/labs/bp-29-priority-notification-system/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    preferences.py
    dedupe.py
    scoring.py
    router.py
    audit.py
  tests/
    test_priority_notification_system.py
```

## Related Material

- [Priority Notification System Lab](../../examples/agent-workflow/labs/bp-29-priority-notification-system/)
- [Priority Notification System Diagram Package](../diagrams/priority-notification-system/)
- [Agent Workflow Example](../../examples/agent-workflow/)
