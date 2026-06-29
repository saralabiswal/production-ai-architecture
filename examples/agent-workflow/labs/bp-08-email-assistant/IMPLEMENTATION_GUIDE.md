# AI-powered Email Assistant Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Email Assistant lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/email-assistant/code-calling-sequence.md) for the numbered runtime flow
- [EmailAssistantService.handle()](app/service.py) as the main code path
- [test_email_assistant.py](tests/test_email_assistant.py) as executable proof of behavior

## Mental Model

An email assistant is a bounded agent around a mailbox.

It should help triage, draft, and organize messages. It should not silently send external email, approve payments, handle legal matters, or execute side effects without policy approval.

Main idea:

```text
Email request
  -> idempotency check
  -> mailbox lookup
  -> request policy
  -> intent classification
  -> context retrieval
  -> action planning
  -> action policy
  -> safe tool execution
  -> draft creation
  -> audit
  -> stable response
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_email_assistant.py](tests/test_email_assistant.py) | Executable assistant scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | Message, request, intent, action, draft, response, and audit contracts | You want the data shapes. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/policy.py](app/policy.py) | Request and side-effect gates | You want safety boundaries. |
| [app/intent.py](app/intent.py) | Intent classifier | You want triage behavior. |
| [app/context.py](app/context.py) | Drafting context | You want grounded response inputs. |
| [app/planner.py](app/planner.py) | Tool-action proposal | You want autonomy boundaries. |
| [app/tools.py](app/tools.py) | Safe deterministic tools | You want side-effect behavior. |
| [app/drafting.py](app/drafting.py) | Draft reply composer | You want final output shaping. |
| [app/audit.py](app/audit.py) | Terminal audit trail | You want run evidence. |

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `EmailMessage(...)` in tests | Builds mailbox messages. | Tests show the incoming email contract. |
| 02 | `service.ingest(...)` | Loads messages into `MailboxStore`. | The workflow reads from a mailbox boundary. |
| 03 | `EmailRequest(...)` | Builds user, message ID, idempotency key, and autonomy flag. | The request controls permitted autonomy. |
| 04 | `EmailAssistantService.handle()` | Main method; read top to bottom. | This is the executable architecture flow. |
| 05 | `evaluate_request()` | Blocks missing messages, sensitive data, and external send requests. | Policy runs before agent work. |
| 06 | `classify()` | Maps the email to a bounded intent. | The rest of the workflow uses stable intent labels. |
| 07 | `retrieve()` | Loads drafting context. | Drafting should use explicit context, not hidden assumptions. |
| 08 | `plan()` | Proposes a side effect. | Proposal is separate from execution. |
| 09 | `evaluate_action()` | Approves, denies, or routes the tool action to review. | Side effects require a second gate. |
| 10 | `execute()` | Runs only approved safe tools. | The lab has no auto-send tool. |
| 11 | `compose()` | Builds a user-reviewed draft. | The assistant helps; the user remains in control. |
| 12 | `audit.write()` | Records terminal run evidence. | Assistant activity needs traceability. |

## Main Method

Read [EmailAssistantService.handle()](app/service.py) in one sitting.

It has four control gates:

1. **Idempotency gate**: repeated keys return stored results.
2. **Request policy gate**: missing messages, unsupported actions, sensitive data, and external send requests stop early.
3. **Action policy gate**: proposed side effects are checked before execution.
4. **Audit gate**: every terminal run is recorded.

## Learning Exercises

1. Add thread memory so follow-up emails inherit prior context.
2. Add a safe `label_message` tool.
3. Add organization-specific writing style templates.
4. Add calendar availability lookup before creating a hold.
5. Add a human approval queue for external sending.
