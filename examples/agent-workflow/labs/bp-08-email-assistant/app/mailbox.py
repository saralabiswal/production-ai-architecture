"""In-memory mailbox for the Email Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import EmailMessage


class MailboxStore:
    """Store incoming messages by ID.

    Purpose: production assistants read messages through a mail provider API.
    The lab uses an in-memory store so the workflow can focus on policy,
    intent, context, drafting, tools, and audit.
    """

    def __init__(self) -> None:
        self._messages: dict[str, EmailMessage] = {}

    def add(self, messages: list[EmailMessage]) -> None:
        """Sequence 02: load messages before processing requests."""

        for message in messages:
            self._messages[message.message_id] = message

    def get(self, message_id: str) -> EmailMessage | None:
        """Sequence 05: return one message by ID."""

        return self._messages.get(message_id)
