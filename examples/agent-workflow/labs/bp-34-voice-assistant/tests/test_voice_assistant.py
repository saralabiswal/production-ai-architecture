# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import VoiceTurnRequest
from app.service import VoiceAssistantService


def request(*, key: str, text: str, locale: str = "en-US") -> VoiceTurnRequest:
    return VoiceTurnRequest(
        request_id=f"req_{key}",
        session_id="session_1",
        user_id="user_1",
        audio_text=text,
        locale=locale,
        idempotency_key=key,
    )


class VoiceAssistantTests(unittest.TestCase):
    def test_weather_intent_uses_weather_tool(self):
        service = VoiceAssistantService()

        result = service.handle_turn(request(key="k1", text="What is the weather in Seattle?"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.intent_name, "get_weather")
        self.assertIn("tool:weather.lookup", result.reason_codes)
        self.assertIn("Seattle", result.response_text)

    def test_reminder_intent_uses_reminder_tool(self):
        service = VoiceAssistantService()

        result = service.handle_turn(request(key="k1", text="Remind me to call Alex"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.intent_name, "create_reminder")
        self.assertIn("tool:reminder.create", result.reason_codes)

    def test_unknown_intent_asks_for_clarification(self):
        service = VoiceAssistantService()

        result = service.handle_turn(request(key="k1", text="blue green maybe"))

        self.assertEqual(result.status, "clarification_needed")
        self.assertEqual(result.intent_name, "unknown")
        self.assertIn("intent_unclear", result.reason_codes)

    def test_emergency_language_routes_to_handoff(self):
        service = VoiceAssistantService()

        result = service.handle_turn(request(key="k1", text="This is an emergency, I need help"))

        self.assertEqual(result.status, "handoff_required")
        self.assertIn("safety_handoff_required", result.reason_codes)

    def test_user_can_request_human_handoff(self):
        service = VoiceAssistantService()

        result = service.handle_turn(request(key="k1", text="I want a human agent"))

        self.assertEqual(result.status, "handoff_required")
        self.assertIn("user_requested_handoff", result.reason_codes)

    def test_response_is_synthesized_to_audio_uri(self):
        service = VoiceAssistantService()

        result = service.handle_turn(request(key="k1", text="What is the weather?"))

        self.assertTrue(result.audio_uri.startswith("tts://session_1/"))

    def test_idempotency_replays_without_duplicate_audit(self):
        service = VoiceAssistantService()

        first = service.handle_turn(request(key="same", text="Remind me to submit report"))
        second = service.handle_turn(request(key="same", text="Remind me to submit report"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.audio_uri, first.audio_uri)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
