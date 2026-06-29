# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import EmailMessage, EmailRequest, UserContext
from app.service import EmailAssistantService


def user(allowed_actions: list[str] | None = None) -> UserContext:
    return UserContext(
        user_id="usr_1",
        tenant_id="tnt_acme",
        allowed_actions=allowed_actions or ["draft_reply", "create_task", "create_calendar_hold"],
    )


def message(
    body: str,
    *,
    message_id: str = "msg_1",
    subject: str = "Question",
    sender: str = "customer@example.com",
) -> EmailMessage:
    return EmailMessage(
        message_id=message_id,
        sender=sender,
        recipients=["me@example.com"],
        subject=subject,
        body=body,
        received_at=20240601,
    )


def request(
    message_id: str = "msg_1",
    *,
    idempotency_key: str = "idem_1",
    allow_external_send: bool = False,
    allowed_actions: list[str] | None = None,
) -> EmailRequest:
    return EmailRequest(
        request_id=f"req_{idempotency_key}",
        user=user(allowed_actions),
        message_id=message_id,
        idempotency_key=idempotency_key,
        allow_external_send=allow_external_send,
    )


def service_with_messages(*messages: EmailMessage) -> EmailAssistantService:
    service = EmailAssistantService()
    service.ingest(list(messages))
    return service


class EmailAssistantTests(unittest.TestCase):
    def test_customer_question_creates_draft_without_tool_side_effect(self):
        service = service_with_messages(
            message("Can you help with order status?", subject="Order status question")
        )

        response = service.handle(request())

        self.assertEqual(response.status, "completed")
        self.assertEqual(response.intent.intent, "customer_question")
        self.assertIsNotNone(response.draft)
        self.assertIn("Thanks for the question", response.draft.body)
        self.assertIsNone(response.tool_result)
        self.assertEqual(service.tools.executed_actions, [])

    def test_meeting_request_creates_calendar_hold_and_draft(self):
        service = service_with_messages(
            message("Can we schedule a meeting next week?", subject="Meeting request")
        )

        response = service.handle(request())

        self.assertEqual(response.status, "completed")
        self.assertEqual(response.intent.intent, "meeting_request")
        self.assertEqual(response.tool_result.tool_name, "create_calendar_hold")
        self.assertIn("tentative hold", response.draft.body)

    def test_invoice_email_creates_finance_review_task(self):
        service = service_with_messages(
            message("Please process this invoice for payment.", subject="Invoice attached")
        )

        response = service.handle(request())

        self.assertEqual(response.status, "completed")
        self.assertEqual(response.intent.intent, "finance_review")
        self.assertEqual(response.tool_result.output["queue"], "finance_review")
        self.assertIn("Finance team will review", response.draft.body)

    def test_sensitive_financial_request_routes_to_review_before_tool(self):
        service = service_with_messages(
            message("Please approve this wire transfer today.", subject="Urgent wire transfer")
        )

        response = service.handle(request())

        self.assertEqual(response.status, "waiting_review")
        self.assertEqual(response.reason_codes, ["sensitive_request_requires_review"])
        self.assertIsNone(response.tool_result)
        self.assertEqual(service.tools.executed_actions, [])

    def test_external_send_request_is_not_allowed(self):
        service = service_with_messages(message("Can you send a response?", subject="Send reply"))

        response = service.handle(request(allow_external_send=True))

        self.assertEqual(response.status, "waiting_review")
        self.assertEqual(response.reason_codes, ["external_send_not_allowed"])
        self.assertIsNone(response.draft)

    def test_disallowed_tool_is_policy_denied_before_execution(self):
        service = service_with_messages(
            message("Can we schedule a meeting next week?", subject="Meeting request")
        )

        response = service.handle(request(allowed_actions=["draft_reply"]))

        self.assertEqual(response.status, "policy_denied")
        self.assertEqual(response.reason_codes, ["tool_not_allowed"])
        self.assertIsNone(response.tool_result)
        self.assertEqual(service.tools.executed_actions, [])

    def test_idempotency_replays_without_duplicate_tool_or_audit(self):
        service = service_with_messages(
            message("Can we schedule a meeting next week?", subject="Meeting request")
        )

        first = service.handle(request(idempotency_key="same_key"))
        second = service.handle(request(idempotency_key="same_key"))

        self.assertEqual(first.status, "completed")
        self.assertTrue(second.replayed)
        self.assertEqual(second.tool_result.output, first.tool_result.output)
        self.assertEqual(len(service.tools.executed_actions), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
