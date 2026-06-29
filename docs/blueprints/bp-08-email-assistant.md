# BP-08 Design an AI-powered Email Assistant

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
| ID | BP-08 |
| Area | Agentic AI |
| Difficulty | Medium |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

An AI-powered email assistant helps users triage messages, draft replies, organize follow-ups, create tasks, and prepare calendar actions.

The production challenge is bounded autonomy. Reading an email, classifying it, drafting a reply, creating a task, scheduling a tentative hold, and sending an external response have different risk levels. The system must keep these steps explicit, policy-controlled, auditable, and user-approved where needed.

Core principle:

> An email assistant should assist the mailbox owner, not become an uncontrolled sender. Drafting and side effects must pass separate policy gates.

## Problem Definition

The system must process an email message, infer intent, retrieve safe context, propose an action, enforce policy, create a draft response, and optionally execute approved low-risk tools.

The design must handle:

- mailbox identity and delegated access
- message and thread retrieval
- sensitive data detection
- intent classification
- context retrieval for grounded drafting
- safe tool actions such as labels, tasks, and calendar holds
- review routing for financial, legal, credential, health, or external-send actions
- idempotency for tool execution
- user-visible draft creation
- audit evidence for assistant activity

## Core Requirements

### Functional Requirements

- Accept a request with user, tenant, message ID, requested action, idempotency key, and autonomy flags.
- Load the requested message from a mailbox boundary.
- Run request policy before classification or tools.
- Classify the email into bounded intents such as customer question, meeting request, finance review, low-value, or sensitive request.
- Retrieve approved context such as signature, policy, account notes, or calendar guidance.
- Plan a bounded action such as draft reply, create task, create label, or create calendar hold.
- Run action policy before any side effect.
- Execute only approved idempotent tools.
- Compose a user-reviewed draft; do not send automatically by default.
- Write audit events for completed, denied, and review-routed outcomes.

### Non-Functional Requirements

- Mailbox access must be least privilege and user-consented.
- External sending should require explicit user approval.
- Side effects must be idempotent.
- Sensitive data should be minimized in logs and prompts.
- Drafting should be grounded in explicit context snippets.
- Policy, prompt, tool, and model versions should be traceable.
- Review queues should be available for risky actions.

## Logical Architecture

[Logical architecture diagram](../diagrams/email-assistant/logical.md)

```text
Mailbox owner
  -> Email assistant service
  -> Idempotency check
  -> Mailbox lookup
  -> Request policy
  -> Intent classification
  -> Context retrieval
  -> Action planning
  -> Action policy
  -> Safe tool execution
  -> Draft composition
  -> Audit
  -> Stable response
```

The assistant should not treat a generated plan as permission to act. Tool execution is a separate, policy-approved step.

## Technical Architecture

[Physical architecture diagram](../diagrams/email-assistant/physical.md)

| Component | Responsibility |
| --- | --- |
| Mail Client Extension | Lets the user request help on a selected message |
| Assistant API | Authenticates user, validates request, and starts trace |
| Mailbox Provider | Reads messages and creates drafts through delegated permissions |
| Identity and Consent | Enforces tenant, user, mailbox, and scope boundaries |
| Policy Engine | Evaluates request, draft, and tool risk |
| Intent Classifier | Maps message to bounded workflow intent |
| Context Store | Provides approved policy, signature, account, and calendar snippets |
| Action Planner | Proposes bounded tool actions |
| Tool Executor | Runs approved idempotent tools |
| Approval Queue | Routes risky drafts and actions for human approval |
| Audit Store | Records message ID, status, intent, tool, reason codes, and trace ID |
| Metrics and Traces | Tracks latency, denial, review, acceptance, and tool quality |

## Runtime Flow

[Runtime sequence diagram](../diagrams/email-assistant/runtime-sequence.md)

1. User asks the assistant to process a selected email.
2. Service checks idempotency key.
3. Service loads the email from the mailbox provider.
4. Request policy checks message availability, sensitive data, and autonomy flags.
5. If policy denies or requires review, the service writes audit and stops.
6. Intent classifier maps the message to a bounded intent.
7. Context store returns approved snippets for drafting.
8. Action planner proposes a side effect if one is useful.
9. Action policy approves, denies, or routes the side effect to review.
10. Approved safe tool runs, such as task creation or tentative calendar hold.
11. Draft composer creates a user-reviewed draft.
12. Service writes audit evidence and returns a stable response.

## Data Model

### Email Request

```json
{
  "request_id": "req_123",
  "user_id": "usr_1",
  "tenant_id": "tnt_acme",
  "message_id": "msg_123",
  "idempotency_key": "idem_123",
  "requested_action": "assist",
  "allow_external_send": false
}
```

### Intent Result

```json
{
  "intent": "meeting_request",
  "confidence": 0.88,
  "reason_codes": ["meeting_terms"]
}
```

### Proposed Tool Action

```json
{
  "tool_name": "create_calendar_hold",
  "parameters": {
    "message_id": "msg_123",
    "duration_minutes": "30"
  },
  "requires_review": false
}
```

### Email Draft

```json
{
  "subject": "Re: Meeting request",
  "to": ["customer@example.com"],
  "body": "Thanks for reaching out. I can meet Tuesday morning or Wednesday afternoon.",
  "citations": ["calendar_policy", "signature"]
}
```

## API and Event Contracts

### Assistant API

```http
POST /v1/email/assist
Authorization: Bearer <token>
Idempotency-Key: idem_123
Content-Type: application/json
```

```json
{
  "message_id": "msg_123",
  "requested_action": "assist",
  "allow_external_send": false
}
```

### Audit Event

```json
{
  "request_id": "req_123",
  "user_id": "usr_1",
  "message_id": "msg_123",
  "status": "completed",
  "intent": "meeting_request",
  "tool_name": "create_calendar_hold",
  "reason_codes": []
}
```

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Duplicate idempotency key | Return stored response without duplicate tools |
| Message not found | Return `policy_denied` with reason code |
| Sensitive data found | Route to review or secure channel |
| External send requested | Route to review; do not send automatically |
| Tool not allowed | Return `policy_denied` before execution |
| Tool timeout | Return draft without tool result or route to retry based on policy |
| Approval queue unavailable | Keep risky action blocked and alert operations |
| Audit write failure | Alert operations and avoid silent success |

## Security, Privacy, and Policy

Production controls should include:

- delegated mailbox consent
- least-privilege mail, calendar, and task scopes
- tenant and mailbox isolation
- no automatic external sending by default
- sensitive data and data-loss prevention checks
- approval workflow for legal, finance, health, credential, and send actions
- prompt and draft validation
- raw content minimization in logs
- idempotency for every side effect
- immutable audit records

## Observability

Track:

- intent distribution
- review routing rate
- policy denial rate
- draft acceptance and edit distance
- tool execution count and failure rate
- latency by stage
- mailbox provider errors
- approval queue age
- audit failure rate
- user feedback and disablement rate

## Reference Implementation Shape

The runnable reference lab lives in [examples/agent-workflow/labs/bp-08-email-assistant](../../examples/agent-workflow/labs/bp-08-email-assistant/).

```text
examples/agent-workflow/labs/bp-08-email-assistant/
  README.md                 quick start, behavior examples, run/test commands
  IMPLEMENTATION_GUIDE.md   code navigation path and calling sequence
  PRODUCTION_HARDENING.md   production options and trade-offs
  production_reference.py   commented production contracts
  app/
    service.py              bounded assistant orchestration
    schemas.py              user, message, request, intent, draft, action, audit dataclasses
    mailbox.py              in-memory mailbox store
    intent.py               deterministic intent classifier
    context.py              approved context retrieval
    planner.py              proposed tool actions
    policy.py               request and action gates
    tools.py                safe deterministic tool executor
    drafting.py             draft composer
    audit.py                in-memory terminal audit events
  tests/
    test_email_assistant.py
```

Recommended code reading path:

1. `tests/test_email_assistant.py`: read behavior expectations first.
2. `app/schemas.py`: understand message, request, action, draft, and response contracts.
3. `app/service.py`: read `EmailAssistantService.handle()` from top to bottom.
4. `app/policy.py`: inspect request and action gates.
5. `app/intent.py`, `app/context.py`, and `app/planner.py`: see classify, retrieve, and plan stages.
6. `app/tools.py`: see safe side effects.
7. `app/drafting.py`: see how final drafts are shaped.
8. `app/audit.py`: see terminal run evidence.

## Design Trade-Offs

| Decision | Option A | Option B | Recommendation |
| --- | --- | --- | --- |
| Sending | Auto-send generated email | Create drafts for user review | Default to draft only |
| Tool permissions | Let planner execute tools | Gate every proposed tool | Use explicit action policy |
| Context | Hidden mailbox-wide memory | Approved snippets and selected thread context | Keep context visible and scoped |
| Sensitive email | Let model decide | Route through policy/review | Use deterministic policy gates |
| Side effects | Best-effort execution | Idempotent tools | Require idempotency |
| Logging | Store raw body | Store IDs, hashes, and reason codes | Minimize content logging |

## Production Hardening Checklist

- Mailbox scopes are least privilege.
- External send requires explicit user approval.
- Sensitive data policy runs before model/tool work.
- Drafts are validated before presentation.
- Tools are idempotent and auditable.
- Approval queue exists for risky actions.
- Prompt, model, policy, and tool versions are recorded.
- Audit does not store unnecessary raw email content.
- User feedback is captured for quality evaluation.

## Related Material

- [Email Assistant Lab](../../examples/agent-workflow/labs/bp-08-email-assistant/)
- [Email Assistant Diagram Package](../diagrams/email-assistant/)
- [Agent Workflow Example](../../examples/agent-workflow/)
