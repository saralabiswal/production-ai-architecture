"""Main orchestration for the Conversational AI Memory lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .policy import decide_memory_write, evaluate_request
from .responder import MemoryAwareResponder
from .schemas import MemoryRequest, MemoryResponse
from .store import ConversationStore, DurableMemoryStore


class ConversationalMemoryService:
    """Run one memory-aware conversational turn."""

    def __init__(
        self,
        conversations: ConversationStore | None = None,
        memories: DurableMemoryStore | None = None,
        responder: MemoryAwareResponder | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.conversations = conversations or ConversationStore()
        self.memories = memories or DurableMemoryStore()
        self.responder = responder or MemoryAwareResponder()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, MemoryResponse] = {}

    def handle(self, request: MemoryRequest) -> MemoryResponse:
        """Sequence 01-12: execute one memory-aware turn."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        if request.delete_memory:
            deleted = self.memories.delete_for_user(request.user_id)
            return self._finish(request, "memory_deleted", f"Deleted {deleted} durable memories.", [], None, ["memory_deleted"])

        policy_errors = evaluate_request(request)
        if policy_errors:
            return self._finish(request, "policy_denied", "Memory is not enabled for this request.", [], None, policy_errors)

        recent = self.conversations.recent(request.session_id)
        recalled = self.memories.recall(request.user_id, request.message)
        answer = self.responder.respond(request, recent, recalled)
        memory_decision = decide_memory_write(request)
        stored_memory_id = None
        if memory_decision.should_store and memory_decision.text and memory_decision.category:
            stored_memory_id = self.memories.add(
                request.user_id,
                memory_decision.text,
                memory_decision.category,
                request.request_id,
            )

        self.conversations.append(request.session_id, "user", request.message)
        self.conversations.append(request.session_id, "assistant", answer)
        return self._finish(
            request,
            "completed",
            answer,
            [memory.memory_id for memory in recalled],
            stored_memory_id,
            memory_decision.reason_codes,
        )

    def _finish(self, request, status, answer, recalled_memory_ids, stored_memory_id, reason_codes):
        event = self.audit.write(request, status, recalled_memory_ids, stored_memory_id, reason_codes)
        result = MemoryResponse(
            request_id=request.request_id,
            status=status,
            answer=answer,
            recalled_memory_ids=list(recalled_memory_ids),
            stored_memory_id=stored_memory_id,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = result
        return result
