# AI Content Moderation Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light AI content moderation system for blueprint `BP-05`.

It is intentionally not only a classifier. The service owns a governance workflow around classification signals, channel policy, review queues, quarantine, user strikes, appeals, audit, and idempotent replay.

## What It Demonstrates

- deterministic safety classification
- channel-aware policy
- strict-channel blocking
- review queue routing
- self-harm escalation
- blocked content quarantine
- repeat-offense strike escalation
- limited evidence packets
- appeal workflow
- immutable-style audit events
- idempotent replay before duplicate side effects

## Module Map

```text
app/
  service.py       moderation orchestration and control gates
  schemas.py       request, signal, decision, evidence, review, audit, result dataclasses
  classifier.py    deterministic safety classifier
  policy.py        channel-aware action policy
  review.py        review queue and quarantine store
  reputation.py    user strike store
  audit.py         content hashing and audit events
tests/
  test_ai_content_moderation.py
```

## Recommended Code Reading Path

Start with behavior before reading every helper module:

1. `tests/test_ai_content_moderation.py`: see the expected moderation scenarios.
2. `app/schemas.py`: understand request, signal, decision, evidence, and result objects.
3. `app/service.py`: read `ContentModerationService.moderate()` from top to bottom.
4. `app/classifier.py`: see deterministic safety signals.
5. `app/policy.py`: inspect channel, severity, and repeat-offense policy.
6. `app/review.py`: inspect review queue and quarantine behavior.
7. `app/reputation.py`: see strike accounting.
8. `app/audit.py`: see content hashing and audit events.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/ai-content-moderation/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/ai-content-moderation/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/governance-moderation/labs/bp-05-content-moderation/tests
```

Expected result:

```text
Ran 8 tests
OK
```

## Behavior Examples

Safe content:

- classifier returns no safety signals
- policy returns `allow`
- no evidence packet or review item is created

Medium harassment:

- classifier returns `harassment`
- policy returns `review`
- review item is created with status `pending`

Strict channel:

- spam-like content in `kids-community` is blocked
- content is quarantined
- user receives a strike

High severity:

- hate or violence content is blocked
- evidence packet is created
- content is quarantined

Self-harm:

- critical self-harm content is escalated
- review item status is `escalated`
- content is quarantined

Repeat offense:

- user with two prior strikes posts medium-risk content
- policy upgrades from review to block

Appeal:

- prior moderated content can create an appeal review item
- appeal creation is audited

Idempotent replay:

- repeated idempotency key returns original result
- no duplicate strike, quarantine, review item, or audit event is created

## Related Blueprint and Pattern

- [BP-05 AI Content Moderation](../../../../docs/blueprints/bp-05-content-moderation.md)
- [Governance and Human Review Pattern](../../../../docs/patterns/governance-and-human-review.md)
- [Diagram Package](../../../../docs/diagrams/ai-content-moderation/)
- [Governance Moderation Example](../../)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
