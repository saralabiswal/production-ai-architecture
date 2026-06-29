"""Conversation state and idempotency storage for the support chatbot lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .schemas import Checkpoint, ConversationState, SupportMessage, SupportResponse


def checkpoint(index: int, status: str, detail: str) -> Checkpoint:
    """Create a numbered checkpoint for readable workflow traces."""

    return Checkpoint(checkpoint_id=f"cp_{index:02d}", status=status, detail=detail)


class ConversationStore:
    """In-memory conversation and terminal-result store.

    Purpose: production bots need durable conversation state and idempotency.
    This lab keeps both in memory so behavior is visible and testable.
    """

    def __init__(self) -> None:
        """Initialize empty conversation and idempotency stores."""

        self._conversations: dict[str, ConversationState] = {}
        self._results: dict[str, SupportResponse] = {}

    def load(self, conversation_id: str) -> ConversationState:
        """Sequence 05: load conversation memory before planning a response."""

        return self._conversations.get(conversation_id, ConversationState(conversation_id))

    def append(
        self,
        conversation_id: str,
        user_text: str,
        assistant_text: str,
        last_intent: str | None,
        open_ticket_id: str | None = None,
    ) -> None:
        """Sequence 15: persist the latest user and assistant turn."""

        current = self.load(conversation_id)
        messages = [
            *current.messages,
            SupportMessage(role="user", text=user_text),
            SupportMessage(role="assistant", text=assistant_text),
        ]
        self._conversations[conversation_id] = ConversationState(
            conversation_id=conversation_id,
            messages=messages,
            open_ticket_id=open_ticket_id or current.open_ticket_id,
            last_intent=last_intent,
        )

    def get_result(self, idempotency_key: str | None) -> SupportResponse | None:
        """Sequence 03: return a previous terminal result when a retry repeats."""

        if not idempotency_key:
            return None
        result = self._results.get(idempotency_key)
        if result is None:
            return None
        return replace(result, replayed=True)

    def save_result(self, idempotency_key: str | None, result: SupportResponse) -> None:
        """Sequence 16: store terminal results for retry-safe replay."""

        if idempotency_key:
            self._results[idempotency_key] = result
