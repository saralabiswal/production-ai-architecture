# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates notification prioritization. A production system needs stronger event ingestion, policy, user controls, fatigue management, delivery guarantees, and observability.

Reference code sketch: [production_reference.py](production_reference.py)

## Event Processing

- Normalize events from many sources.
- Deduplicate by source, entity, user, and time window.
- Use durable queues and retryable delivery.
- Preserve event lineage for audit.

## Prioritization

- Combine severity, user role, entity ownership, recency, and learned preferences.
- Respect quiet hours while allowing emergency overrides.
- Use digest windows for medium-priority notifications.
- Suppress low-value repeats.

## User Control

- Let users configure channels, quiet hours, muted types, and escalation contacts.
- Explain why a notification was delivered or suppressed.

## Observability

- Track delivery rate, suppression rate, digest rate, duplicate rate, acknowledgement time, unsubscribe/mute rate, and missed-critical incidents.
