# Customer Support Chatbot Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light customer support chatbot for blueprint `BP-02`.

It is intentionally not a free-form chatbot. The bot owns a bounded support workflow around request policy, conversation state, intent classification, approved knowledge, proposed actions, action policy, tool execution, human handoff, and idempotent replay.

## What It Demonstrates

- conversation state loading
- idempotency before tool execution
- sensitive-data policy before intent work
- deterministic support intent classification
- approved knowledge retrieval
- action planning before tool execution
- authentication and refund-review gates
- human handoff for escalation language
- deterministic support tools
- stable response shape for every terminal path

## Module Map

```text
app/
  service.py         support-chatbot orchestration and control gates
  schemas.py         request, state, intent, knowledge, action, response dataclasses
  conversation.py    in-memory conversation state and idempotency replay
  policy.py          request and action policy checks
  intent.py          deterministic intent classifier
  knowledge.py       in-memory support knowledge retrieval
  tools.py           action planner and deterministic tool executor
tests/
  test_customer_support_chatbot.py
```

## Recommended Code Reading Path

Start with the behavior before reading every helper module:

1. `tests/test_customer_support_chatbot.py`: see the expected support scenarios.
2. `app/schemas.py`: understand the request, intent, action, and response objects.
3. `app/service.py`: read `CustomerSupportChatbotService.handle()` from top to bottom.
4. `app/policy.py`: inspect request policy and action policy separately.
5. `app/intent.py`: see the bounded intent vocabulary.
6. `app/knowledge.py`: see deterministic support knowledge retrieval.
7. `app/tools.py`: inspect proposed actions and approved tool execution.
8. `app/conversation.py`: see state loading and idempotency replay.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/customer-support-chatbot/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/customer-support-chatbot/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-02-customer-support-chatbot/tests
```

Expected result:

```text
Ran 7 tests
OK
```

## Behavior Examples

Refund policy:

- customer asks about the refund window
- bot classifies `refund_policy`
- knowledge article `kb_refund_30` is returned
- no support tool executes

Order status:

- authenticated customer asks where an order is
- bot classifies `order_status`
- action policy allows `lookup_order`
- response includes tracking information

Unauthenticated order status:

- customer asks for shipment status without authentication
- action policy requires handoff
- no tool executes

Sensitive data:

- customer sends credit-card or secret-like text
- request policy denies before intent classification
- response status is `policy_denied`

Escalation:

- customer asks for a manager or uses escalation language
- request policy routes to human handoff
- response status is `waiting_handoff`

Technical issue:

- customer reports a bug or error
- bot creates a support ticket
- response includes the deterministic ticket ID

Idempotent replay:

- repeated request uses the same idempotency key
- first response is returned with `replayed=true`
- tool call count does not increase

## Related Blueprint and Pattern

- [BP-02 Customer Support Chatbot](../../../../docs/blueprints/bp-02-customer-support-chatbot.md)
- [Agent Orchestration Pattern](../../../../docs/patterns/agent-orchestration.md)
- [Diagram Package](../../../../docs/diagrams/customer-support-chatbot/)
- [Agent Workflow Example](../../)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
