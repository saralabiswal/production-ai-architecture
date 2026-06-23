"""Production reference sketch for an AI-powered Email Assistant.

This file is intentionally not wired into the lab tests. It shows the
production boundaries that replace the in-memory MVP pieces.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class MailMessage:
    """Provider-normalized mailbox message."""

    message_id: str
    thread_id: str
    sender: str
    recipients: list[str]
    subject: str
    body_reference: str
    labels: list[str]


@dataclass(frozen=True)
class DraftApprovalRequest:
    """Human approval packet for risky actions."""

    request_id: str
    message_id: str
    proposed_subject: str
    proposed_body: str
    proposed_action: str
    reason_codes: list[str]


class MailProvider(Protocol):
    """Production boundary for mailbox read and draft operations."""

    def get_message(self, user_id: str, message_id: str) -> MailMessage:
        """Read one message through delegated mailbox permissions."""

    def create_draft(self, user_id: str, thread_id: str, subject: str, body: str) -> str:
        """Create a user-visible draft but do not send it."""


class CalendarProvider(Protocol):
    """Production boundary for calendar availability and tentative holds."""

    def create_tentative_hold(self, user_id: str, message_id: str, duration_minutes: int) -> str:
        """Create an idempotent tentative hold for user review."""


class TaskProvider(Protocol):
    """Production boundary for task and review queue creation."""

    def create_task(self, user_id: str, queue: str, message_id: str) -> str:
        """Create an idempotent task for a bounded side effect."""


class ApprovalQueue(Protocol):
    """Production boundary for actions that need human approval."""

    def submit(self, approval: DraftApprovalRequest) -> str:
        """Route risky drafts or actions to a reviewer or mailbox owner."""


class PolicyEngine(Protocol):
    """Production boundary for request, draft, and tool policy."""

    def evaluate(self, context: dict) -> dict:
        """Return allowed, review_required, and reason_codes."""


class EmailAuditSink(Protocol):
    """Production boundary for assistant run evidence."""

    def write(self, event: dict) -> None:
        """Persist message ID, status, tool, policy, and trace evidence."""


# Example production control path:
#
# 1. Authenticate user and verify mailbox scopes.
# 2. Read the message through the mail provider.
# 3. Run request policy and sensitive-data checks.
# 4. Classify intent using a model or deterministic classifier.
# 5. Retrieve approved context: thread history, calendar hints, account notes.
# 6. Propose a bounded action such as draft, label, task, or calendar hold.
# 7. Run action policy before any side effect.
# 8. Execute only approved idempotent tools.
# 9. Create a draft for user review; do not send automatically.
# 10. Route risky actions to approval and write audit evidence.
