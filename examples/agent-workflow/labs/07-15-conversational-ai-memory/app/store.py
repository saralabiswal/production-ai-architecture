"""Session and durable memory stores.

This file is intentionally small because the lab focuses on memory boundaries,
not database plumbing. In production these two stores would usually be separate:

- conversation turns: short-lived cache such as Redis, scoped to one session
- durable memories: governed database/vector store, scoped to one user
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import ConversationTurn, MemoryRecord


def tokenize(text: str) -> set[str]:
    """Normalize text before matching a prompt against stored memories.

    The first draft used ``text.lower().split()``, which treats ``Python?`` and
    ``Python`` as different words. This helper strips punctuation so the lab
    demonstrates the memory idea without accidental punctuation misses.
    """

    return set(re.findall(r"[a-z0-9]+", text.lower()))


class ConversationStore:
    """Ephemeral per-session conversation context.

    Ephemeral means this context helps the current chat feel continuous, but it
    is not treated as long-term memory. If the session changes or expires, these
    turns can disappear without violating the user's durable memory controls.
    """

    def __init__(self) -> None:
        self.turns: dict[str, list[ConversationTurn]] = {}

    def append(self, session_id: str, role: str, text: str) -> None:
        """Add one user or assistant turn to the current session history."""

        self.turns.setdefault(session_id, []).append(ConversationTurn(role, text))

    def recent(self, session_id: str, limit: int = 4) -> list[ConversationTurn]:
        """Return the most recent turns so the responder can continue locally."""

        return self.turns.get(session_id, [])[-limit:]


class DurableMemoryStore:
    """Long-term user memory store.

    Durable memory survives across sessions. That is useful for preferences like
    "I prefer Python examples", but risky for secrets or regulated data. The
    service only writes here after consent and policy checks approve the turn.
    """

    def __init__(self) -> None:
        self.records: list[MemoryRecord] = []

    def recall(self, user_id: str, message: str) -> list[MemoryRecord]:
        """Sequence 04: retrieve simple relevant memories for the user.

        The lab uses token overlap instead of embeddings:

        - request "Can you use Python?" becomes {"can", "you", "use", "python"}
        - memory "I prefer Python examples" becomes {"i", "prefer", "python", "examples"}
        - the shared token is {"python"}, so the memory is relevant

        A production implementation would replace this with a vector search and
        metadata filters, but keep the same user isolation rule.
        """

        words = tokenize(message)
        return [
            record
            for record in self.records
            if record.user_id == user_id and words & tokenize(record.text)
        ][:3]

    def add(self, user_id: str, text: str, category: str, request_id: str) -> str:
        """Sequence 08: store approved durable memory.

        The generated ID keeps tests deterministic. Real systems should use a
        database-generated ID or UUID and persist policy/version metadata too.
        """

        memory_id = f"mem_{len(self.records) + 1}"
        self.records.append(MemoryRecord(memory_id, user_id, text, category, request_id))
        return memory_id

    def delete_for_user(self, user_id: str) -> int:
        """Delete all durable memories for one user.

        This models a "forget me" or "clear my memory" control. Production
        systems also need deletion evidence and propagation to indexes/backups.
        """

        before = len(self.records)
        self.records = [record for record in self.records if record.user_id != user_id]
        return before - len(self.records)
