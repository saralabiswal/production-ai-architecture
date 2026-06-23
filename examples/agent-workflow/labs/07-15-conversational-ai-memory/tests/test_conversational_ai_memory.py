# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import MemoryRequest
from app.service import ConversationalMemoryService


def request(message: str, *, key="idem_1", consent=True, delete=False):
    return MemoryRequest(
        request_id=f"req_{key}",
        user_id="user_1",
        session_id="session_1",
        message=message,
        idempotency_key=key,
        consent_flags=["memory_enabled"] if consent else [],
        delete_memory=delete,
    )


class ConversationalMemoryTests(unittest.TestCase):
    def test_explicit_memory_is_stored(self):
        service = ConversationalMemoryService()

        result = service.handle(request("remember that I prefer Python examples"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.stored_memory_id, "mem_1")
        self.assertEqual(service.memories.records[0].text, "I prefer Python examples")

    def test_recalled_memory_is_used_in_later_turn(self):
        service = ConversationalMemoryService()
        service.handle(request("remember that I prefer Python examples", key="k1"))

        result = service.handle(request("Can you use Python?", key="k2"))

        self.assertEqual(result.recalled_memory_ids, ["mem_1"])
        self.assertIn("what I remember", result.answer)

    def test_missing_consent_denies_memory_use(self):
        service = ConversationalMemoryService()

        result = service.handle(request("remember that I prefer Python", consent=False))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(service.memories.records, [])

    def test_sensitive_memory_is_not_stored(self):
        service = ConversationalMemoryService()

        result = service.handle(request("remember that my password is secret"))

        self.assertEqual(result.stored_memory_id, None)
        self.assertEqual(result.reason_codes, ["sensitive_memory_blocked"])

    def test_delete_memory_removes_records(self):
        service = ConversationalMemoryService()
        service.handle(request("remember that I prefer Python examples", key="k1"))

        result = service.handle(request("delete memory", key="k2", delete=True))

        self.assertEqual(result.status, "memory_deleted")
        self.assertEqual(service.memories.records, [])

    def test_session_context_is_ephemeral(self):
        service = ConversationalMemoryService()
        first = service.handle(request("Hello", key="k1"))
        second = service.handle(request("Continue", key="k2"))

        self.assertEqual(first.status, "completed")
        self.assertIn("Continuing this session", second.answer)

    def test_idempotency_replays_without_duplicate_memory_or_audit(self):
        service = ConversationalMemoryService()

        first = service.handle(request("remember that I prefer Python examples", key="same"))
        second = service.handle(request("remember that I prefer Python examples", key="same"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.stored_memory_id, first.stored_memory_id)
        self.assertEqual(len(service.memories.records), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
