"""Typed contracts for the multi-agent workflow lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WorkflowRequest:
    """Sequence 01: one multi-agent workflow request."""

    request_id: str
    tenant_id: str
    goal: str
    idempotency_key: str


@dataclass(frozen=True)
class AgentTask:
    """A planned unit of work assigned to a role-specific agent."""

    task_id: str
    role: str
    instruction: str
    depends_on: list[str]


@dataclass(frozen=True)
class AgentResult:
    """Output written by one agent after a task completes."""

    task_id: str
    role: str
    output: str
    reason_codes: list[str]


@dataclass(frozen=True)
class WorkflowPlan:
    """Ordered plan with dependencies between agent tasks."""

    plan_id: str
    tasks: list[AgentTask]


@dataclass(frozen=True)
class ReviewPacket:
    """Human-review packet for conflicting agent outputs."""

    review_id: str
    request_id: str
    reason_codes: list[str]


@dataclass(frozen=True)
class WorkflowDecision:
    """Final workflow outcome."""

    request_id: str
    status: str
    results: list[AgentResult]
    reason_codes: list[str]
    review_id: str | None = None
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Audit record for a multi-agent workflow."""

    event_id: str
    request_id: str
    status: str
    task_count: int
    reason_codes: list[str]
