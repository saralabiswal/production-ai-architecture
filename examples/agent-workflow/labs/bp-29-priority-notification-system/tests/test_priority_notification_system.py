# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import NotificationEvent
from app.service import PriorityNotificationService


def event(
    *,
    key: str,
    user: str = "user_1",
    event_type: str = "incident",
    title: str = "Production incident",
    body: str = "Payment system incident requires attention.",
    severity: int = 5,
    source: str | None = None,
):
    return NotificationEvent(
        event_id=f"evt_{key}",
        tenant_id="tenant_demo",
        user_id=user,
        event_type=event_type,
        title=title,
        body=body,
        severity=severity,
        source_id=source or f"source_{key}",
        idempotency_key=key,
    )


class PriorityNotificationSystemTests(unittest.TestCase):
    def test_high_priority_event_is_delivered(self):
        service = PriorityNotificationService()

        result = service.handle(event(key="k1"))

        self.assertEqual(result.status, "deliver")
        self.assertEqual(result.channel, "push")
        self.assertIn("priority_delivery", result.reason_codes)

    def test_quiet_hours_send_high_priority_to_digest(self):
        service = PriorityNotificationService()

        result = service.handle(event(key="k1", user="quiet_user"))

        self.assertEqual(result.status, "digest")
        self.assertEqual(result.channel, None)
        self.assertIn("quiet_hours_digest", result.reason_codes)

    def test_low_priority_event_is_suppressed(self):
        service = PriorityNotificationService()

        result = service.handle(event(key="k1", event_type="news", title="FYI update", body="General update.", severity=1))

        self.assertEqual(result.status, "suppress")
        self.assertIn("low_priority_suppressed", result.reason_codes)

    def test_muted_event_type_is_suppressed_before_dedupe(self):
        service = PriorityNotificationService()

        result = service.handle(event(key="k1", user="muted_user", event_type="marketing"))

        self.assertEqual(result.status, "suppressed")
        self.assertEqual(result.reason_codes, ["event_type_muted"])

    def test_duplicate_source_is_suppressed(self):
        service = PriorityNotificationService()
        service.handle(event(key="k1", source="same_source"))

        result = service.handle(event(key="k2", source="same_source"))

        self.assertEqual(result.status, "suppressed")
        self.assertEqual(result.reason_codes, ["duplicate_source"])

    def test_security_event_gets_boost(self):
        service = PriorityNotificationService()

        result = service.handle(event(key="k1", event_type="security", title="Login alert", severity=3))

        self.assertGreaterEqual(result.priority_score, 50)
        self.assertIn("security_boost", result.reason_codes)

    def test_idempotency_replays_without_duplicate_audit(self):
        service = PriorityNotificationService()

        first = service.handle(event(key="same"))
        second = service.handle(event(key="same"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.status, first.status)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
