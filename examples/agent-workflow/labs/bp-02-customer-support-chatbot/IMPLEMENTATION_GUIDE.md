# Customer Support Chatbot Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Customer Support Chatbot lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/customer-support-chatbot/code-calling-sequence.md) for the numbered runtime flow
- [CustomerSupportChatbotService.handle()](app/service.py) as the main code path
- [test_customer_support_chatbot.py](tests/test_customer_support_chatbot.py) as executable proof of behavior

## How to Use This Guide

Do not read the files alphabetically. Read the request path first, then inspect the helper modules that support each gate.

Recommended setup:

1. Open this guide.
2. Open [docs/diagrams/customer-support-chatbot/code-calling-sequence.md](../../../../docs/diagrams/customer-support-chatbot/code-calling-sequence.md).
3. Open [app/service.py](app/service.py).
4. Search the code for `Sequence 01`, `Sequence 04`, `Gate 1`, `Gate 2`, and so on.
5. After each section, run or inspect the matching test in [tests/test_customer_support_chatbot.py](tests/test_customer_support_chatbot.py).

The comments in the code use this format:

```text
Sequence XX: maps code to the code-calling sequence diagram.
Purpose: explains why the method exists.
Gate N: marks an important support-chatbot control decision.
```

## Mental Model

The support chatbot is a bounded workflow around customer conversation handling.

It does not directly answer from an unconstrained model and it does not execute tools because the text sounds plausible. It first checks request policy, loads conversation state, classifies intent, retrieves approved support knowledge, proposes an action, checks action policy, optionally executes a tool, persists state, and returns one stable response shape.

Main idea:

```text
Support request
  -> idempotency check
  -> request policy
  -> conversation state
  -> intent classification
  -> knowledge retrieval
  -> action planning
  -> action policy
  -> tool execution or handoff
  -> response and state persistence
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_customer_support_chatbot.py](tests/test_customer_support_chatbot.py) | Executable support scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | Request, state, intent, action, and response contracts | You want to understand the data moving through the workflow. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/policy.py](app/policy.py) | Request and action policy | You want safety boundaries before classification and tools. |
| [app/intent.py](app/intent.py) | Intent classifier | You want the bounded support vocabulary. |
| [app/knowledge.py](app/knowledge.py) | Knowledge retrieval | You want grounded support-answer behavior. |
| [app/tools.py](app/tools.py) | Action planner and tool executor | You want side-effect boundaries. |
| [app/conversation.py](app/conversation.py) | Conversation state and idempotency | You want memory and retry behavior. |

## First Reading Pass

Read these methods in order:

1. [tests/test_customer_support_chatbot.py](tests/test_customer_support_chatbot.py): scenario setup and expected outcomes
2. [app/schemas.py](app/schemas.py): `SupportRequest`, `ToolAction`, and `SupportResponse`
3. [app/service.py](app/service.py): `CustomerSupportChatbotService.handle()`
4. [app/policy.py](app/policy.py): `evaluate_request()` and `evaluate_action()`
5. [app/intent.py](app/intent.py): `IntentClassifier.classify()`
6. [app/knowledge.py](app/knowledge.py): `SupportKnowledgeBase.retrieve()`
7. [app/tools.py](app/tools.py): `SupportActionPlanner.plan()` and `SupportToolExecutor.execute()`
8. [app/conversation.py](app/conversation.py): `load()`, `append()`, `get_result()`, and `save_result()`

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `tests/test_customer_support_chatbot.py -> request()` | Builds the typed support request. | Tests show the external contract before implementation details. |
| 02 | `service.py -> CustomerSupportChatbotService.handle()` | Main method; read top to bottom. | This is where the architecture becomes executable. |
| 03 | `conversation.py -> get_result()` | Idempotency replay before tools. | Repeated requests must not create duplicate tickets or refunds. |
| 04 | `policy.py -> evaluate_request()` | Sensitive-data and explicit-handoff checks. | Unsafe messages stop before intent classification or tools. |
| 05 | `conversation.py -> load()` | Loads previous support conversation state. | Follow-up messages need bounded memory. |
| 06 | `intent.py -> classify()` | Maps message to controlled support intent. | The rest of the workflow depends on stable intent names. |
| 07 | `knowledge.py -> retrieve()` | Returns approved support articles. | Answers should be grounded in support policy. |
| 09 | `tools.py -> SupportActionPlanner.plan()` | Proposes a support action. | Proposal is not execution. |
| 11 | `policy.py -> evaluate_action()` | Checks authentication, review, and handoff needs. | Tool side effects need deterministic policy. |
| 12 | `tools.py -> SupportToolExecutor.execute()` | Executes an approved support tool. | Tools run only after request and action policy pass. |
| 15-16 | `conversation.py -> append()` and `save_result()` | Persists state and terminal result. | Conversation memory and idempotency stay aligned. |

## Code Calling Sequence

Use [docs/diagrams/customer-support-chatbot/code-calling-sequence.md](../../../../docs/diagrams/customer-support-chatbot/code-calling-sequence.md) while reading [CustomerSupportChatbotService.handle()](app/service.py).

## Main Method

Read [CustomerSupportChatbotService.handle()](app/service.py) in one sitting.

It has six control gates:

1. **Idempotency gate**: repeated keys return the original result before tools.
2. **Request policy gate**: sensitive data and explicit escalation are handled before intent work.
3. **Intent gate**: message text maps to a bounded support intent.
4. **Knowledge gate**: support answers use approved articles.
5. **Action policy gate**: proposed tool side effects are checked before execution.
6. **Tool gate**: only approved actions execute.

## Scenario Walkthroughs

### Refund Policy

Expected result:

- status is `completed`
- intent is `refund_policy`
- answer cites `kb_refund_30`
- no tool executes

Test to read:

- `test_refund_policy_answer_uses_knowledge_without_tool()`

### Authenticated Order Status

Expected result:

- status is `completed`
- intent is `order_status`
- `lookup_order` executes
- answer includes tracking ID

Test to read:

- `test_authenticated_order_status_executes_lookup_tool()`

### Unauthenticated Order Status

Expected result:

- status is `waiting_handoff`
- reason includes `authentication_required`
- no tool executes

Test to read:

- `test_unauthenticated_order_status_routes_to_handoff()`

### Sensitive Data

Expected result:

- status is `policy_denied`
- intent is absent
- no tool executes

Test to read:

- `test_sensitive_data_is_denied_before_intent_and_tools()`

## Learning Exercises

1. Add a sentiment classifier and route very negative sentiment to handoff.
2. Add tenant-specific support policies.
3. Add a support queue priority field to `ToolAction`.
4. Add a conversation summarizer after five turns.
5. Add a fake customer-profile service and restrict refund actions by eligibility.
