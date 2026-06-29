# Conversational AI Memory Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [ConversationalMemoryService.handle()](app/service.py) and [test_conversational_ai_memory.py](tests/test_conversational_ai_memory.py).

## Mental Model

Conversational memory is not just a longer chat transcript. It is a governed memory system around a chat experience.

```text
Conversation turn
  -> idempotency check
  -> consent policy
  -> recall durable user memories
  -> compose response with session context and recalled memory
  -> decide whether the new turn may become memory
  -> write session turns
  -> audit terminal outcome
```

## The Two Kinds of Memory

| Memory Type | Example | Lifetime | Control |
| --- | --- | --- | --- |
| Session context | "Continue from my last message" | short-lived session | can expire naturally |
| Durable memory | "I prefer Python examples" | cross-session | requires consent, policy, deletion |

The important design decision is that every durable memory read and write goes through explicit policy. Session turns help local conversation flow, but they should not silently become long-term memory.

## Main Gates

1. **Idempotency gate**: repeated request keys return the same result without duplicate memory writes.
2. **Consent gate**: durable memory is not used unless `memory_enabled` is present.
3. **Recall gate**: only memories owned by the same user can be recalled.
4. **Write gate**: only explicit or low-risk preference signals are stored.
5. **Sensitive-data gate**: secrets and regulated data are blocked from durable memory.
6. **Deletion gate**: users can remove durable memories.
7. **Audit gate**: each terminal outcome is recorded once.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `policy.py` | Consent and memory-write decisions |
| `store.py` | Session and durable-memory stores |
| `responder.py` | Response composer using recalled memory |
| `audit.py` | Evidence record |
| `schemas.py` | Typed contracts |

## Reading Path

1. Start with `schemas.py` to understand the objects.
2. Read `service.py` from `handle()` top to bottom.
3. Read `policy.py` to see which memories can be stored.
4. Read `store.py` to compare session context and durable memory.
5. Read `tests/test_conversational_ai_memory.py` to connect behavior to scenarios.

## Learning Exercises

1. Add memory categories such as preference, profile, project, and instruction.
2. Add memory expiration and user-visible memory review.
3. Replace token overlap with vector recall and metadata filters.
4. Add a reviewer queue for ambiguous memory writes.
5. Add per-tenant retention policy.
