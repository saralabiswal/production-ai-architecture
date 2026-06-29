# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import ChatRequest
from app.service import MultiTenantChatbotService


def request(*, key: str, tenant: str = "tenant_retail", channel: str = "web", message: str = "How do returns work?"):
    return ChatRequest(
        request_id=f"req_{key}",
        tenant_id=tenant,
        user_id="user_1",
        channel=channel,
        message=message,
        idempotency_key=key,
    )


class MultiTenantChatbotPlatformTests(unittest.TestCase):
    def test_tenant_branded_answer_uses_tenant_knowledge(self):
        service = MultiTenantChatbotService()

        result = service.chat(request(key="k1"))

        self.assertEqual(result.status, "answered")
        self.assertIn("Retail Assist", result.answer)
        self.assertEqual(result.article_ids, ["retail_returns"])

    def test_tenant_isolation_prevents_cross_tenant_knowledge(self):
        service = MultiTenantChatbotService()

        result = service.chat(request(key="k1", tenant="tenant_bank", message="How do returns work?"))

        self.assertEqual(result.article_ids, [])
        self.assertIn("Bank Assist", result.answer)
        self.assertNotIn("Retail", result.answer)

    def test_disabled_tenant_is_denied(self):
        service = MultiTenantChatbotService()

        result = service.chat(request(key="k1", tenant="tenant_disabled"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["tenant_disabled"])

    def test_channel_policy_is_enforced(self):
        service = MultiTenantChatbotService()

        result = service.chat(request(key="k1", tenant="tenant_bank", channel="sms"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["channel_not_allowed"])

    def test_unknown_tenant_is_denied(self):
        service = MultiTenantChatbotService()

        result = service.chat(request(key="k1", tenant="missing"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["unknown_tenant"])

    def test_tenant_quota_is_enforced(self):
        service = MultiTenantChatbotService()
        service.chat(request(key="k1"))
        service.chat(request(key="k2"))

        result = service.chat(request(key="k3"))

        self.assertEqual(result.status, "quota_denied")
        self.assertEqual(result.reason_codes, ["tenant_message_quota_exceeded"])

    def test_idempotency_replays_without_duplicate_quota_or_audit(self):
        service = MultiTenantChatbotService()

        first = service.chat(request(key="same"))
        second = service.chat(request(key="same"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.answer, first.answer)
        self.assertEqual(service.quota.usage["tenant_retail"], 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
