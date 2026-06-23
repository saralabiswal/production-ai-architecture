"""Production reference sketch for conversational AI memory.

This file is intentionally a sketch. It names the production seams a real
implementation would need without requiring external services for the lab.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class ConsentService(Protocol):
    def memory_allowed(self, user_id: str, tenant_id: str, purpose: str) -> bool:
        """Return True only when durable memory is enabled for this user/purpose."""


class MemoryClassifier(Protocol):
    def classify(self, text: str) -> dict:
        """Return category, sensitivity, retention policy, and write confidence."""


class DurableMemoryRepository(Protocol):
    def search(self, user_id: str, query: str, filters: dict) -> list[dict]:
        """Return user-owned memories relevant to the current turn."""

    def write(self, user_id: str, memory: dict) -> str:
        """Persist one approved memory and return its durable ID."""

    def delete_for_user(self, user_id: str) -> int:
        """Delete durable memories and trigger deletion propagation."""


class PromptAssembler(Protocol):
    def build(self, user_message: str, memories: list[dict], session_turns: list[dict]) -> list[dict]:
        """Build the final model prompt with bounded memory injection."""


class MemoryAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist consent, recall, write, delete, and replay evidence."""


# Production path:
# 1. Check idempotency so retries do not duplicate memory writes.
# 2. Verify consent for durable memory reads and writes.
# 3. Retrieve only user-owned memories that match tenant/product filters.
# 4. Assemble a bounded prompt with recalled memories and session context.
# 5. Classify the new turn before writing any durable memory.
# 6. Reject sensitive or low-confidence memory writes.
# 7. Persist approved memory with consent, policy, and retention metadata.
# 8. Audit recall, write, delete, denied, and replay outcomes.
