"""Behavior tests for the Customer Support Chatbot learning lab.

Read these tests after `CustomerSupportChatbotService.handle()`.

Learning format:
- Setup: create a focused support request.
- Exercise: call `service.handle(request)`.
- Assert: verify policy, intent, retrieval, action, tool execution, handoff, or replay.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import SupportRequest
from app.service import CustomerSupportChatbotService


def request(message: str, **overrides) -> SupportRequest:
    """Build a typed support request with test-friendly defaults."""

    payload = {
        "tenant_id": "tnt_demo",
        "user_id": "usr_1",
        "conversation_id": "conv_1",
        "request_id": "req_1",
        "message": message,
    }
    payload.update(overrides)
    return SupportRequest(**payload)


class CustomerSupportChatbotTests(unittest.TestCase):
    """Core service-level tests for support chatbot control gates."""

    def test_refund_policy_answer_uses_knowledge_without_tool(self):
        """Gate 3: policy questions are answered from approved knowledge."""

        service = CustomerSupportChatbotService()

        result = service.handle(request("What is the refund window?"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.intent.intent, "refund_policy")
        self.assertIsNone(result.proposed_action)
        self.assertIsNone(result.tool_result)
        self.assertEqual(result.policy_decision.reason_codes, [])
        self.assertIn("kb_refund_30", result.answer)

    def test_authenticated_order_status_executes_lookup_tool(self):
        """Gate 5: authenticated order status requests can execute lookup."""

        service = CustomerSupportChatbotService()

        result = service.handle(
            request("Where is my order status?", authenticated=True)
        )

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.intent.intent, "order_status")
        self.assertEqual(result.tool_result.tool_name, "lookup_order")
        self.assertIn("trk_demo_123", result.answer)
        self.assertEqual(service.tools.call_counts["lookup_order"], 1)

    def test_unauthenticated_order_status_routes_to_handoff(self):
        """Gate 4: authenticated tools wait for human support when unauthenticated."""

        service = CustomerSupportChatbotService()

        result = service.handle(request("Where is my shipment?"))

        self.assertEqual(result.status, "waiting_handoff")
        self.assertIn("authentication_required", result.policy_decision.reason_codes)
        self.assertEqual(service.tools.call_counts, {})

    def test_sensitive_data_is_denied_before_intent_and_tools(self):
        """Gate 1: sensitive data is denied before intent classification work."""

        service = CustomerSupportChatbotService()

        result = service.handle(request("My credit card is 4111 1111 1111 1111"))

        self.assertEqual(result.status, "policy_denied")
        self.assertIn("sensitive_data_detected", result.policy_decision.reason_codes)
        self.assertIsNone(result.intent)
        self.assertEqual(service.tools.call_counts, {})

    def test_angry_customer_routes_to_human_handoff(self):
        """Gate 1: explicit escalation language routes to human support."""

        service = CustomerSupportChatbotService()

        result = service.handle(request("I am angry and want a manager now"))

        self.assertEqual(result.status, "waiting_handoff")
        self.assertIn("human_handoff_requested", result.policy_decision.reason_codes)
        self.assertIsNone(result.tool_result)

    def test_technical_issue_creates_ticket(self):
        """Gate 5: technical issue intent can create a support ticket."""

        service = CustomerSupportChatbotService()

        result = service.handle(request("The app is broken with error 500", authenticated=True))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.intent.intent, "technical_issue")
        self.assertEqual(result.tool_result.tool_name, "create_ticket")
        self.assertIn("case_demo_123", result.answer)

    def test_idempotency_replays_without_second_tool_call(self):
        """Gate 0: repeated idempotency key replays the first terminal result."""

        service = CustomerSupportChatbotService()
        req = request(
            "Where is my order status?",
            authenticated=True,
            idempotency_key="idem_support_123",
        )

        first = service.handle(req)
        second = service.handle(req)

        self.assertEqual(first.run_id, second.run_id)
        self.assertTrue(second.replayed)
        self.assertEqual(service.tools.call_counts["lookup_order"], 1)


if __name__ == "__main__":
    unittest.main()
