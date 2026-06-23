"""Typed contracts for the Email Assistant lab.

Comment format used in this lab:

- Sequence XX: maps code to `docs/diagrams/email-assistant/code-calling-sequence.md`.
- Gate N: marks a bounded-autonomy control point.
- Purpose: explains why the object or method exists in the architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class UserContext:
    """Sequence 01: authenticated mailbox owner and policy context."""

    user_id: str
    tenant_id: str
    allowed_actions: list[str] = field(default_factory=lambda: ["draft_reply", "create_task", "create_calendar_hold"])


@dataclass(frozen=True)
class EmailMessage:
    """Sequence 02: one incoming email message to process.

    Purpose: the assistant needs the message content plus sender/recipient
    context before it can classify intent, retrieve helpful context, or draft a
    safe response.
    """

    message_id: str
    sender: str
    recipients: list[str]
    subject: str
    body: str
    received_at: int
    labels: list[str] = field(default_factory=list)
    attachments: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class EmailRequest:
    """Sequence 03: request to process one email with bounded autonomy."""

    request_id: str
    user: UserContext
    message_id: str
    idempotency_key: str
    requested_action: str = "assist"
    allow_external_send: bool = False


@dataclass(frozen=True)
class IntentResult:
    """Detected email intent and confidence."""

    intent: str
    confidence: float
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ContextSnippet:
    """Small piece of safe context used for drafting."""

    snippet_id: str
    text: str


@dataclass(frozen=True)
class ToolAction:
    """Proposed side effect. Proposal is not execution."""

    tool_name: str
    parameters: dict[str, str]
    requires_review: bool = False


@dataclass(frozen=True)
class ToolResult:
    """Result from an approved deterministic tool."""

    tool_name: str
    status: str
    output: dict[str, str]


@dataclass(frozen=True)
class EmailDraft:
    """Drafted assistant response that remains under user control."""

    subject: str
    body: str
    to: list[str]
    citations: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class PolicyDecision:
    """Policy output used by request and action gates."""

    allowed: bool
    review_required: bool = False
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class EmailAssistantResponse:
    """Stable response shape for completed, denied, review, and replayed runs."""

    request_id: str
    status: str
    intent: IntentResult | None
    draft: EmailDraft | None
    proposed_action: ToolAction | None
    tool_result: ToolResult | None
    reason_codes: list[str] = field(default_factory=list)
    trace_id: str = ""
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Sequence 15: terminal evidence for one email-assistant run."""

    request_id: str
    user_id: str
    message_id: str
    status: str
    intent: str | None
    tool_name: str | None
    reason_codes: list[str]
