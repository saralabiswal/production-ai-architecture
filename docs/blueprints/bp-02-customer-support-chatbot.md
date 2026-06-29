# BP-02 Design an AI-powered Customer Support Chatbot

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
| ID | BP-02 |
| Area | Agentic AI |
| Difficulty | Medium |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

An AI-powered customer support chatbot helps customers answer product, order, billing, and troubleshooting questions while routing sensitive or high-impact cases to human support.

The production challenge is not only natural language response quality. The hard parts are identity, conversation state, approved knowledge, safe tool execution, escalation, audit, evaluation, and customer experience under uncertainty. The model or classifier may identify intent, but deterministic services must enforce policy, account access, tool permissions, handoff, and observability.

## Problem Definition

The system must accept a customer message, understand the support intent, retrieve approved policy or troubleshooting knowledge, decide whether a tool action is needed, enforce policy, execute allowed tools, and return a grounded answer or human handoff state.

The design must handle:

- anonymous and authenticated customers
- account-specific data access
- sensitive data in chat
- conversation memory
- knowledge freshness
- refunds and other high-impact actions
- duplicate retries
- escalation to human agents
- audit and quality evaluation

## Core Requirements

### Functional Requirements

- Accept customer messages with tenant, user, conversation, and request metadata.
- Load bounded conversation state.
- Detect sensitive data and explicit escalation language.
- Classify the support intent using a controlled vocabulary.
- Retrieve approved support knowledge.
- Propose support actions before executing tools.
- Require authentication for account-specific tools.
- Route high-risk actions to human handoff.
- Persist conversation state and terminal responses.
- Support idempotency so retries do not duplicate tickets, refunds, or tool calls.

### Non-Functional Requirements

- Keep tenant and customer boundaries explicit.
- Do not expose account data without authentication.
- Ground policy answers in approved knowledge.
- Preserve article IDs and source URIs in responses and audit.
- Make handoff a first-class terminal state.
- Provide traces, metrics, audit events, and evaluation samples.
- Keep response latency acceptable for interactive chat.

## Logical Architecture

[Logical architecture diagram](../diagrams/customer-support-chatbot/logical.md)

```text
Customer
-> Chat API
-> Request policy
-> Conversation state
-> Intent classifier
-> Knowledge retrieval
-> Action planner
-> Action policy
-> Tool executor or human handoff
-> Stable response
-> Audit, metrics, evaluation
```

Key principle:

> The chatbot may propose an answer or action. Deterministic services enforce account access, policy, tool execution, handoff, and audit.

## Technical Architecture

[Physical architecture diagram](../diagrams/customer-support-chatbot/physical.md)

| Component | Responsibility |
| --- | --- |
| Chat API | Accept messages, identity, conversation ID, and idempotency key |
| Identity Service | Resolve customer authentication and account context |
| Conversation Store | Persist messages, summaries, open ticket IDs, and last intent |
| Request Policy | Deny sensitive data and route escalation language |
| Intent Classifier | Map text to a controlled support intent |
| Knowledge Service | Retrieve approved support articles and runbooks |
| Action Planner | Propose order lookup, refund workflow, ticket, or no action |
| Action Policy | Check authentication, entitlement, review, and handoff rules |
| Tool Executor | Execute approved support tools with idempotency |
| Handoff Queue | Send context to human support agents |
| Audit Log | Record request, intent, policy, knowledge, tool, and trace evidence |
| Evaluation System | Score groundedness, handoff correctness, tool precision, and customer outcomes |

## Runtime Flow

[Runtime sequence diagram](../diagrams/customer-support-chatbot/runtime-sequence.md)

1. Customer submits a message with conversation and idempotency metadata.
2. The service checks whether the idempotency key already has a terminal result.
3. Request policy denies sensitive data or routes explicit escalation to handoff.
4. Conversation state is loaded.
5. Intent classifier maps the message to a bounded support intent.
6. Knowledge retrieval returns approved articles.
7. Action planner proposes a support action or no action.
8. Action policy checks authentication, review, refund, and handoff requirements.
9. If handoff is required, the system returns `waiting_handoff`.
10. If a tool is allowed, the tool executor runs the approved action.
11. The service drafts a grounded response.
12. Conversation state and idempotency result are stored.
13. Audit, metrics, and evaluation samples are written.
14. The service returns one stable response shape.

## Data Model

### Support Request

```json
{
  "tenant_id": "tnt_demo",
  "user_id": "usr_1",
  "conversation_id": "conv_1",
  "request_id": "req_1",
  "message": "Where is my order status?",
  "customer_tier": "standard",
  "authenticated": true,
  "idempotency_key": "idem_123"
}
```

### Support Response Statuses

| Status | Meaning |
| --- | --- |
| `completed` | Bot answered or executed an approved tool |
| `policy_denied` | Message violated request policy |
| `waiting_handoff` | Human support is required before further action |

### Support Action

```json
{
  "tool_name": "lookup_order",
  "purpose": "Retrieve latest shipment status for the customer.",
  "input": {
    "user_id": "usr_1"
  },
  "requires_authentication": true,
  "requires_review": false
}
```

## API, Tool, and Event Contracts

### Request Contract

```http
POST /v1/support/chat
Authorization: Bearer <token>
Idempotency-Key: idem_123
Content-Type: application/json
```

```json
{
  "conversation_id": "conv_1",
  "message": "The app is broken with error 500",
  "customer_tier": "standard",
  "authenticated": true
}
```

### Handoff Packet

```json
{
  "conversation_id": "conv_1",
  "intent": "refund_exception",
  "reason_codes": ["refund_review_required"],
  "retrieved_articles": ["kb_refund_30"],
  "proposed_action": "start_refund",
  "trace_id": "trace_abc123"
}
```

## Failure Handling

- Duplicate idempotency keys return the original terminal result.
- Sensitive data is denied before intent classification.
- Unauthenticated account-specific tools route to handoff.
- Refund exceptions and account closure route to handoff.
- Tool failures should return a typed degraded or handoff state.
- Knowledge misses should avoid invented policy and route to clarification or handoff.
- Handoff queue failures should be visible through audit and operations alerts.

## Security, Privacy, and Policy

Support bots often handle private account data. Production policy should include:

- authentication before account-specific answers
- tenant and customer isolation
- sensitive-data redaction
- knowledge access tiers
- refund and payment review
- account-closure review
- escalation language detection
- secure handoff to human agents
- audit for every tool call

The bot should never rely on a customer typing an account number, payment card, or password into chat as proof of identity.

## Observability

Track:

- request status
- intent and confidence
- knowledge article IDs
- policy-denial reason
- handoff reason
- tool name, status, duration, and idempotency key
- answer latency
- repeated-contact rate
- customer satisfaction
- trace ID across chat, knowledge, tool, handoff, and support resolution

## Evaluation

Maintain golden support conversations by intent:

- refund policy
- order status
- technical issue
- billing issue
- escalation
- account closure
- ambiguous general question

Evaluate:

- intent accuracy
- grounded answer quality
- citation correctness
- handoff correctness
- tool precision
- authentication enforcement
- repeated-contact reduction
- human-agent override rate

## Cost and Latency Trade-Offs

Support chat is interactive, so the fast path should be optimized:

- use lightweight intent classification before expensive generation
- retrieve only top support articles
- execute tools only when needed
- hand off instead of deep reasoning for high-risk actions
- summarize long conversations asynchronously
- cache public FAQ answers while avoiding account-specific cache leakage

## Runnable Reference

The runnable reference lab lives in [examples/agent-workflow/labs/bp-02-customer-support-chatbot](../../examples/agent-workflow/labs/bp-02-customer-support-chatbot/).

Use the [Customer Support Chatbot diagram package](../diagrams/customer-support-chatbot/) and [code calling sequence](../diagrams/customer-support-chatbot/code-calling-sequence.md) while reading the lab.

The lab demonstrates:

- request policy before intent classification
- conversation state loading
- deterministic intent classification
- support knowledge retrieval
- action planning before tool execution
- action policy and handoff
- idempotent tool replay

## Design Review Questions

- What customer data requires authentication?
- Which actions require human handoff?
- What support knowledge is approved for customer-facing answers?
- How is sensitive data handled in chat text?
- How are duplicate tool calls prevented?
- How does the human support agent see bot context?
- How do we evaluate false automation and false handoff?

## References

- [Agent Orchestration Pattern](../patterns/agent-orchestration.md)
- [Agent Workflow Example](../../examples/agent-workflow/)
- [Customer Support Chatbot Lab](../../examples/agent-workflow/labs/bp-02-customer-support-chatbot/)
- [Customer Support Chatbot Diagrams](../diagrams/customer-support-chatbot/)
