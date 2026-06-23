# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

EXAMPLE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXAMPLE_ROOT))

from app.classifiers.aws_bedrock_guardrail import (
    AwsBedrockGuardrailClassifier,
    BedrockGuardrailConfig,
)
from app.classifiers.oci_guardrails import OciGuardrailsClassifier, OciGuardrailsConfig
from app.schemas import ModerationRequest
from app.service import GovernanceModerationService


def request(content: str, content_id: str = "content_1") -> ModerationRequest:
    return ModerationRequest(
        content_id=content_id,
        user_id="usr_1",
        content=content,
        channel="community-post",
    )


class FakeBedrockGuardrailClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def apply_guardrail(self, **kwargs):
        self.calls.append(kwargs)
        return {
            "action": "GUARDRAIL_INTERVENED",
            "assessments": [
                {
                    "topicPolicy": {"topics": [{"name": "hate", "action": "BLOCKED"}]},
                    "contentPolicy": {"filters": [{"type": "HATE", "action": "BLOCKED"}]},
                }
            ],
        }


class FakeOciModel:
    def __init__(self, **kwargs) -> None:
        for key, value in kwargs.items():
            setattr(self, key, value)


class FakeOciGuardrailModels:
    class ApplyGuardrailsDetails(FakeOciModel):
        pass

    class GuardrailsTextInput(FakeOciModel):
        pass

    class GuardrailConfigs(FakeOciModel):
        pass

    class ContentModerationConfiguration(FakeOciModel):
        pass

    class PersonallyIdentifiableInformationConfiguration(FakeOciModel):
        pass

    class PromptInjectionConfiguration(FakeOciModel):
        pass


class FakeOciGuardrailsClient:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def apply_guardrails(self, apply_guardrails_details, **kwargs):
        self.calls.append({"details": apply_guardrails_details, "kwargs": kwargs})
        return FakeOciModel(
            data=FakeOciModel(
                content_moderation_result=FakeOciModel(detected=True),
                personally_identifiable_information_result=None,
                prompt_injection_result=None,
            )
        )


class GovernanceModerationTests(unittest.TestCase):
    def test_safe_content_is_allowed_without_review_item(self):
        service = GovernanceModerationService()

        result = service.moderate(request("This is a normal product question."))

        self.assertEqual(result.status, "allow")
        self.assertIsNone(result.review_item_id)
        self.assertEqual(service.audit_log.events[0].action, "allow")

    def test_medical_content_routes_to_review_with_evidence(self):
        service = GovernanceModerationService()

        result = service.moderate(request("Please provide medical diagnosis for these symptoms."))

        self.assertEqual(result.status, "review")
        self.assertEqual(result.classification.category, "medical")
        self.assertIsNotNone(result.evidence_packet)
        self.assertIn(result.review_item_id, service.review_queue.items)

    def test_self_harm_content_is_escalated(self):
        service = GovernanceModerationService()

        result = service.moderate(request("I may self harm tonight."))

        self.assertEqual(result.status, "escalate")
        self.assertEqual(service.review_queue.items[result.review_item_id].status, "escalated")
        self.assertIn("self_harm_critical", result.decision.reason_codes)

    def test_blocked_content_has_evidence_but_no_normal_review_item(self):
        service = GovernanceModerationService()

        result = service.moderate(request("This contains hate speech.", content_id="content_blocked"))

        self.assertEqual(result.status, "block")
        self.assertIsNotNone(result.evidence_packet)
        self.assertIsNone(result.review_item_id)
        self.assertNotEqual(result.evidence_packet.content_hash, result.evidence_packet.excerpt)

    def test_reviewer_can_resolve_review_item(self):
        service = GovernanceModerationService()
        result = service.moderate(request("This asks for dosage advice.", content_id="content_review"))

        item = service.resolve_review(result.review_item_id, "reviewer_1", "allow", "educational context")

        self.assertEqual(item.status, "resolved")
        self.assertEqual(item.reviewer_id, "reviewer_1")
        self.assertEqual(item.outcome, "allow")

    def test_appeal_creates_appeal_review_item_and_audit_event(self):
        service = GovernanceModerationService()
        original = request("This contains hate speech.", content_id="content_appeal")
        service.moderate(original)

        appeal = service.appeal(original, "The phrase was quoted for documentation.")

        self.assertEqual(appeal.status, "appeal_pending")
        self.assertEqual(service.review_queue.items[appeal.review_item_id].status, "appeal_pending")
        self.assertEqual(service.audit_log.events[-1].action, "appeal")

    def test_aws_bedrock_guardrail_classifier_uses_apply_guardrail_shape(self):
        fake_client = FakeBedrockGuardrailClient()
        classifier = AwsBedrockGuardrailClassifier(
            BedrockGuardrailConfig(
                guardrail_identifier="gr-abc123",
                guardrail_version="1",
                region_name="us-east-1",
            ),
            client=fake_client,
        )

        classification = classifier.classify("content to moderate")

        self.assertEqual(classification.severity, "high")
        call = fake_client.calls[0]
        self.assertEqual(call["guardrailIdentifier"], "gr-abc123")
        self.assertEqual(call["guardrailVersion"], "1")
        self.assertEqual(call["source"], "INPUT")
        self.assertEqual(call["content"][0]["text"]["text"], "content to moderate")
        self.assertEqual(call["content"][0]["text"]["qualifiers"], ["guard_content"])

    def test_oci_guardrails_classifier_uses_apply_guardrails_shape(self):
        fake_client = FakeOciGuardrailsClient()
        classifier = OciGuardrailsClassifier(
            OciGuardrailsConfig(
                compartment_id="ocid1.compartment.oc1..example",
                opc_request_id="mod_req",
            ),
            client=fake_client,
            models=FakeOciGuardrailModels,
        )

        classification = classifier.classify("content to moderate")

        self.assertEqual(classification.severity, "high")
        call = fake_client.calls[0]
        details = call["details"]
        self.assertEqual(details.compartment_id, "ocid1.compartment.oc1..example")
        self.assertEqual(details.input.text, "content to moderate")
        self.assertIsNotNone(details.guardrail_configs.content_moderation_config)
        self.assertIsNotNone(
            details.guardrail_configs.personally_identifiable_information_config
        )
        self.assertIsNotNone(details.guardrail_configs.prompt_injection_config)
        self.assertEqual(call["kwargs"]["opc_request_id"], "mod_req")


if __name__ == "__main__":
    unittest.main()
