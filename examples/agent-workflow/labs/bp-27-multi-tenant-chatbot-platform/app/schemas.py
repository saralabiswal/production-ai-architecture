"""Typed contracts for the multi-tenant chatbot platform lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class TenantConfig:
    """Tenant-specific chatbot configuration."""

    tenant_id: str
    display_name: str
    enabled: bool
    allowed_channels: set[str]
    monthly_message_quota: int


@dataclass(frozen=True)
class ChatRequest:
    """Sequence 01: one chat message inside a tenant boundary."""

    request_id: str
    tenant_id: str
    user_id: str
    channel: str
    message: str
    idempotency_key: str


@dataclass(frozen=True)
class KnowledgeArticle:
    """Tenant-owned knowledge item."""

    article_id: str
    tenant_id: str
    title: str
    body: str
    tags: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class ChatbotResponse:
    """Stable response for answered, denied, quota, and replayed messages."""

    request_id: str
    status: str
    answer: str
    tenant_id: str
    article_ids: list[str]
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for multi-tenant chat decisions."""

    event_id: str
    request_id: str
    tenant_id: str
    status: str
    article_ids: list[str]
    reason_codes: list[str]
