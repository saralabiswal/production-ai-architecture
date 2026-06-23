"""Typed contracts for the Customer Support Chatbot learning lab.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/customer-support-chatbot/code-calling-sequence.md`.
- Gate N: marks a deterministic chatbot control point.
- Purpose: explains why each object exists in a production support architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class SupportMessage:
    """One message in a customer support conversation."""

    role: str
    text: str


@dataclass(frozen=True)
class SupportRequest:
    """Sequence 01: typed request submitted to the support chatbot.

    Purpose: carry tenant, user, conversation, message, entitlement, and retry
    metadata through the workflow as explicit fields.
    """

    tenant_id: str
    user_id: str
    conversation_id: str
    request_id: str
    message: str
    customer_tier: str = "standard"
    authenticated: bool = False
    idempotency_key: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ConversationState:
    """Conversation memory loaded before intent and response planning."""

    conversation_id: str
    messages: list[SupportMessage] = field(default_factory=list)
    open_ticket_id: str | None = None
    last_intent: str | None = None


@dataclass(frozen=True)
class IntentResult:
    """Classifier output used to route the support workflow."""

    intent: str
    confidence: float
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class KnowledgeArticle:
    """One support article returned by the knowledge base."""

    article_id: str
    title: str
    text: str
    source_uri: str
    tags: set[str]


@dataclass(frozen=True)
class ToolAction:
    """Proposed support action before execution.

    Purpose: separate "the bot wants to do this" from "the system permits this
    side effect." Policy can inspect this action before a tool runs.
    """

    tool_name: str
    purpose: str
    input: dict[str, Any]
    requires_authentication: bool = False
    requires_review: bool = False


@dataclass(frozen=True)
class PolicyDecision:
    """Allow, deny, or handoff decision with stable reason codes."""

    allowed: bool
    handoff_required: bool = False
    reason_codes: list[str] = field(default_factory=list)
    risk_tier: str = "standard"


@dataclass(frozen=True)
class ToolResult:
    """Result returned by an approved support tool."""

    tool_name: str
    status: str
    output: dict[str, Any]


@dataclass(frozen=True)
class Checkpoint:
    """Small progress record for learning and audit visibility."""

    checkpoint_id: str
    status: str
    detail: str


@dataclass(frozen=True)
class SupportResponse:
    """Stable terminal response for every support-chatbot path."""

    request_id: str
    conversation_id: str
    run_id: str
    status: str
    answer: str
    intent: IntentResult | None
    policy_decision: PolicyDecision
    knowledge: list[KnowledgeArticle]
    proposed_action: ToolAction | None
    tool_result: ToolResult | None
    checkpoints: list[Checkpoint]
    trace_id: str
    replayed: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Convert nested dataclasses into plain dictionaries for display."""

        return asdict(self)
