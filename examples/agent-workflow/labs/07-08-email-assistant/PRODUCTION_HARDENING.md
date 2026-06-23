# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for an AI-powered email assistant. A production system needs stronger controls around mailbox integration, identity, policy, model prompts, tool permissions, approval workflows, audit, privacy, and feedback.

Reference code sketch: [production_reference.py](production_reference.py)

## Mailbox Integration

- Integrate with a mailbox provider using delegated user consent.
- Store message IDs and metadata, not unnecessary full email bodies.
- Handle threads, replies, forwards, attachments, labels, and folders.
- Respect mailbox retention and deletion policies.

## Identity and Authorization

- Use enterprise identity for mailbox access.
- Enforce tenant, user, mailbox, and delegated-permission boundaries.
- Support least-privilege scopes for read, draft, label, calendar, and task actions.
- Never let a service account read arbitrary mailboxes without explicit policy.

## Policy and Safety

- Block or route sensitive financial, legal, credential, health, and personal-data emails to review.
- Keep sending disabled by default; require explicit user confirmation for external sends.
- Separate draft generation from side-effect execution.
- Apply attachment scanning and data-loss prevention controls.
- Version prompt, policy, and tool configurations.

## Tools and Approval

- Keep tools small and auditable: create draft, label message, create task, create calendar hold.
- Require approval for send, delete, forward, payment, legal, or compliance-sensitive tools.
- Use idempotency keys for every side effect.
- Store tool input and output evidence for audit.

## Model and Prompting

- Ground drafts in explicit context snippets.
- Avoid hidden memory unless it is policy-approved and visible.
- Use structured outputs for intent, action plan, and draft.
- Validate generated drafts for tone, policy, and sensitive data before presenting them.

## Observability

- Track intent distribution, review routing, draft acceptance, edit distance, tool execution, and latency.
- Alert on high denial rates, tool failures, mailbox API errors, and audit failures.
- Sample approved drafts for quality evaluation.

## Privacy

- Minimize logged email content.
- Hash sensitive identifiers in audit where possible.
- Keep approval history and audit trails separate from raw content retention.
- Honor user deletion and enterprise retention requirements.
