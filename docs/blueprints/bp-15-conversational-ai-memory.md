# BP-15 Design a Conversational AI System with Memory Across Sessions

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
| ID | BP-15 |
| Area | Agentic AI |
| Difficulty | Hard |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

A conversational AI system with memory keeps useful context across sessions, such as user preferences, working style, or recurring project details. The hard part is not storage. The hard part is governance: deciding what may be remembered, when it may be recalled, how users control it, and how sensitive information is blocked or deleted.

Core principle:

> Durable memory must be explicit, governed, inspectable, and deletable.

## Core Requirements

- Accept conversational turns with user ID, session ID, consent state, and idempotency key.
- Separate ephemeral session context from durable cross-session memory.
- Require consent before durable memory is read or written.
- Recall only relevant memories owned by the same user.
- Store durable memory only after a write policy approves it.
- Block sensitive durable memories such as credentials, payment data, and regulated personal data.
- Support explicit memory deletion.
- Audit terminal outcomes: completed, denied, deleted, and replayed.
- Replay duplicate requests without duplicate memory writes or audit records.

## Logical Architecture

[Logical architecture diagram](../diagrams/conversational-ai-memory/logical.md)

```text
Conversation turn
  -> Idempotency check
  -> Consent policy
  -> Durable memory recall
  -> Memory-aware response
  -> Memory write decision
  -> Session and durable stores
  -> Audit
  -> Stable memory response
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/conversational-ai-memory/runtime-sequence.md)

1. Client submits a conversation turn.
2. Service checks idempotency key.
3. Delete requests remove durable memories and write audit evidence.
4. Normal requests must pass memory consent policy.
5. Service reads recent session context.
6. Service recalls relevant durable memories for the same user.
7. Responder composes an answer with bounded context.
8. Policy decides whether the new turn should become durable memory.
9. Approved memories are stored.
10. Session turns and audit event are written.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Missing consent | Return `policy_denied` before recall or write |
| Sensitive memory candidate | Complete the turn but do not store memory |
| Delete request | Remove user memories and return `memory_deleted` |
| Duplicate idempotency key | Return prior response without duplicate writes |
| No relevant memory | Answer using session context only |

## Security and Governance

- Provide user-visible memory settings, review, export, edit, and delete workflows.
- Store consent version, policy version, retention class, and source request ID with every memory.
- Keep memory scoped by tenant, user, product, region, and purpose.
- Do not store secrets or regulated data without a specific approved policy.
- Propagate deletion to indexes, caches, and backup retention workflows.
- Minimize sensitive raw text in audit logs.

## Reference Implementation Shape

The runnable reference lab lives in [examples/agent-workflow/labs/bp-15-conversational-ai-memory](../../examples/agent-workflow/labs/bp-15-conversational-ai-memory/).

```text
examples/agent-workflow/labs/bp-15-conversational-ai-memory/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    policy.py
    store.py
    responder.py
    audit.py
  tests/
    test_conversational_ai_memory.py
```

## Related Material

- [Conversational AI Memory Lab](../../examples/agent-workflow/labs/bp-15-conversational-ai-memory/)
- [Conversational AI Memory Diagram Package](../diagrams/conversational-ai-memory/)
- [Agent Workflow Example](../../examples/agent-workflow/)
