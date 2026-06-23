# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for a customer support chatbot. A production chatbot needs stronger controls around identity, knowledge, policy, tool side effects, handoff, observability, evaluation, and operations.

Reference code sketch: [production_reference.py](production_reference.py)

## Identity and Account Context

- Require authenticated account context before exposing order status, billing, refunds, or account actions.
- Separate anonymous FAQ answers from account-specific support tools.
- Propagate tenant, user, conversation, account, and request IDs through every tool call.
- Do not let a model infer identity from chat text.

## Conversation State

- Store conversation history durably with retention and deletion controls.
- Summarize long conversations with traceable source turns.
- Keep state tenant-scoped.
- Treat state as untrusted input and re-run policy on every turn.

## Knowledge

- Ground support answers in approved knowledge articles.
- Preserve article IDs, versions, source URIs, and freshness.
- Route stale or conflicting knowledge to review.
- Separate public support articles from internal-only runbooks.

## Tools and Side Effects

- Require action policy before refund, ticket, account, order, or billing tools.
- Use idempotency keys for every side-effecting operation.
- Make tool input schemas explicit.
- Require review for refunds, account closure, chargebacks, legal threats, and high-value customers.

## Human Handoff

- Treat handoff as a designed state, not a failure.
- Include summary, intent, policy decision, retrieved articles, proposed action, and trace ID for the human agent.
- Track handoff queue, priority, wait time, and resolution outcome.

## Evaluation

- Maintain golden conversations by intent and risk tier.
- Measure intent accuracy, answer groundedness, handoff correctness, tool precision, customer satisfaction, and escalation quality.
- Review false automation: cases where the bot should have handed off but did not.
- Review false handoff: cases where the bot escalated unnecessarily.

## Operations

- Monitor policy-denial rate, handoff rate, tool error rate, knowledge miss rate, and repeated-contact rate.
- Alert on authentication bypass attempts, refund spikes, ticket creation spikes, and audit write failures.
- Use trace IDs across chat, knowledge, tool calls, handoff, and support-agent resolution.
