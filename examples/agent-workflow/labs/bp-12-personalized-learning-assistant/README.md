# Personalized Learning Assistant Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light personalized learning assistant for blueprint `BP-12`.

It is intentionally not a generic chatbot. The service owns a learning workflow around consent, diagnostic assessment, content recommendation, adaptive planning, grounded tutoring response, progress update, audit, and idempotent replay.

## What It Demonstrates

- learner consent and academic-integrity policy
- learner profile with mastered and struggling skills
- deterministic diagnostic assessment
- content catalog recommendation
- adaptive learning plan
- grounded tutoring response with hints and practice prompt
- progress tracking
- audit events for completed and denied turns
- idempotent replay before duplicate progress or audit writes

## Module Map

```text
app/
  service.py       learning-assistant orchestration and control gates
  schemas.py       learner, request, resource, assessment, plan, response, audit dataclasses
  policy.py        consent, mode, and academic-integrity checks
  assessment.py    deterministic diagnostic assessor
  catalog.py       in-memory learning content catalog
  planner.py       adaptive plan builder
  tutor.py         grounded tutor response composer
  progress.py      in-memory progress events
  audit.py         in-memory terminal audit events
tests/
  test_personalized_learning_assistant.py
```

## Recommended Code Reading Path

1. `tests/test_personalized_learning_assistant.py`: see the expected learning scenarios.
2. `app/schemas.py`: understand learner, request, assessment, plan, response, and progress objects.
3. `app/service.py`: read `PersonalizedLearningAssistantService.handle()` from top to bottom.
4. `app/policy.py`: inspect consent and academic-integrity gates.
5. `app/assessment.py`: see target skill and level detection.
6. `app/catalog.py`: see content recommendation.
7. `app/planner.py`: see adaptive activity selection.
8. `app/tutor.py`: see answer, hints, and practice prompt composition.
9. `app/progress.py` and `app/audit.py`: see state updates and terminal evidence.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/personalized-learning-assistant/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/personalized-learning-assistant/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-12-personalized-learning-assistant/tests
```

Expected result:

```text
Ran 7 tests
OK
```

## Behavior Examples

Fraction practice:

- detects target skill `fractions`
- returns guided practice
- records progress as `practice_assigned`

Known struggle:

- struggling skill routes to review-style reteaching
- progress records `review_assigned`

Quiz preference:

- learner style changes activity to `short_quiz`

Consent failure:

- missing consent returns `policy_denied`
- no progress event is written

Academic integrity:

- requests for exam answers or cheating are denied

Idempotent replay:

- repeated idempotency key returns the stored response
- progress and audit events are not duplicated

## Related Blueprint and Pattern

- [BP-12 Personalized Learning Assistant](../../../../docs/blueprints/bp-12-personalized-learning-assistant.md)
- [Agent Workflow Example](../../)
- [Diagram Package](../../../../docs/diagrams/personalized-learning-assistant/)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
