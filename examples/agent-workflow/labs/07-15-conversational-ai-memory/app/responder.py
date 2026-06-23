"""Deterministic conversational response composer."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ConversationTurn, MemoryRecord, MemoryRequest


class MemoryAwareResponder:
    """Compose a response using session context and recalled memories."""

    def respond(
        self,
        request: MemoryRequest,
        recent_turns: list[ConversationTurn],
        memories: list[MemoryRecord],
    ) -> str:
        """Sequence 06: build a memory-aware answer without hidden state."""

        if request.delete_memory:
            return "I deleted the durable memories associated with your account."
        if memories:
            recalled = "; ".join(memory.text for memory in memories)
            return f"I will use what I remember: {recalled}. For this turn: {request.message}"
        if recent_turns:
            return f"Continuing this session: {request.message}"
        return f"I can help with: {request.message}"
