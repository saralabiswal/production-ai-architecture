# Priority Notification System Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small priority notification workflow for blueprint `BP-29`.

It demonstrates how a system can prioritize instead of broadcasting every event to every user.

## What It Demonstrates

- user notification preferences
- muted event types
- duplicate source suppression
- priority scoring
- keyword and security boosts
- quiet-hours digest routing
- low-priority suppression
- audit events
- idempotent replay before duplicate audit writes

## Module Map

```text
app/
  service.py       notification decision orchestration
  schemas.py       event, preference, decision, audit dataclasses
  preferences.py   user preference repository
  dedupe.py        duplicate source suppression
  scoring.py       priority scoring
  router.py        delivery, digest, suppress routing
  audit.py         terminal notification events
tests/
  test_priority_notification_system.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-29-priority-notification-system/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/priority-notification-system/diagrams.html)
- [Blueprint BP-29](../../../../docs/blueprints/bp-29-priority-notification-system.md)
