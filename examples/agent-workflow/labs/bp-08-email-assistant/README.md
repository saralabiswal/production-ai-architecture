# AI-powered Email Assistant Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light AI-powered email assistant for blueprint `BP-08`.

It is intentionally not an auto-send bot. The service owns a bounded workflow around mailbox reads, request policy, intent classification, context retrieval, action planning, action policy, safe tool execution, draft creation, audit, and idempotent replay.

## What It Demonstrates

- mailbox message lookup
- request policy before assistant work
- email intent classification
- context retrieval for grounded drafting
- action planning without immediate execution
- policy checks before side effects
- safe tools for calendar holds and review tasks
- draft replies that remain under user control
- sensitive request review routing
- idempotent replay before duplicate tools or audit writes

## Module Map

```text
app/
  service.py       email-assistant orchestration and control gates
  schemas.py       user, message, request, intent, draft, action, audit dataclasses
  mailbox.py       in-memory mailbox message store
  intent.py        deterministic email intent classifier
  context.py       safe context retrieval for drafting
  planner.py       proposed bounded tool actions
  policy.py        request and action policy checks
  tools.py         deterministic safe tool executor
  drafting.py      deterministic draft composer
  audit.py         in-memory terminal run audit events
tests/
  test_email_assistant.py
```

## Recommended Code Reading Path

1. `tests/test_email_assistant.py`: see the expected assistant scenarios.
2. `app/schemas.py`: understand message, request, intent, action, draft, and response objects.
3. `app/service.py`: read `EmailAssistantService.handle()` from top to bottom.
4. `app/policy.py`: inspect request and action gates.
5. `app/intent.py`: see deterministic intent classification.
6. `app/context.py`: see context used for drafting.
7. `app/planner.py`: see proposed side effects.
8. `app/tools.py`: see safe tool execution.
9. `app/drafting.py`: see final draft creation.
10. `app/audit.py`: see terminal run evidence.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/email-assistant/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/email-assistant/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-08-email-assistant/tests
```

Expected result:

```text
Ran 7 tests
OK
```

## Behavior Examples

Customer question:

- classify intent as `customer_question`
- draft a reply
- no tool side effect runs

Meeting request:

- classify intent as `meeting_request`
- create a tentative calendar hold
- draft a reply mentioning the hold

Invoice email:

- classify intent as `finance_review`
- create a finance review task
- draft a reply explaining the review process

Sensitive request:

- wire transfer or legal terms route to `waiting_review`
- no tool side effect runs

External send request:

- request with `allow_external_send=true` routes to review
- no draft is generated and no send tool exists

Idempotent replay:

- repeated idempotency key returns the stored response
- task/calendar tool and audit event are not duplicated

## Related Blueprint and Pattern

- [BP-08 Email Assistant](../../../../docs/blueprints/bp-08-email-assistant.md)
- [Agent Workflow Example](../../)
- [Diagram Package](../../../../docs/diagrams/email-assistant/)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
