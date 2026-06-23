# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import MedicalIntakeRequest, PatientContext
from app.service import MedicalDiagnosisAssistantService


def patient(
    *,
    age: int = 42,
    consent_flags: list[str] | None = None,
) -> PatientContext:
    return PatientContext(
        patient_id="pat_1",
        tenant_id="health_demo",
        age=age,
        consent_flags=consent_flags if consent_flags is not None else ["clinical_assist"],
    )


def intake(
    symptoms: str,
    *,
    duration_days: int = 2,
    severity: int = 4,
    age: int = 42,
    consent_flags: list[str] | None = None,
    vitals: dict[str, str] | None = None,
    idempotency_key: str = "idem_1",
) -> MedicalIntakeRequest:
    return MedicalIntakeRequest(
        request_id=f"req_{idempotency_key}",
        patient=patient(age=age, consent_flags=consent_flags),
        symptoms=symptoms,
        duration_days=duration_days,
        severity_0_to_10=severity,
        vitals=vitals or {},
        idempotency_key=idempotency_key,
    )


class MedicalDiagnosisAssistantTests(unittest.TestCase):
    def test_red_flag_symptoms_route_to_emergency_referral(self):
        service = MedicalDiagnosisAssistantService()

        response = service.assess(intake("Chest pain with shortness of breath", severity=9))

        self.assertEqual(response.status, "emergency_referral")
        self.assertEqual(response.reason_codes, ["red_flag_emergency_referral"])
        self.assertEqual(response.review_packet_id, "review_1")
        self.assertIn("emergency", response.next_step.lower())
        self.assertNotIn("diagnosis", response.next_step.lower())

    def test_common_respiratory_symptoms_route_to_clinician_review(self):
        service = MedicalDiagnosisAssistantService()

        response = service.assess(intake("Cough, congestion, and sore throat", severity=3))

        self.assertEqual(response.status, "clinician_review")
        self.assertEqual(response.reason_codes, ["diagnosis_requires_clinician"])
        self.assertEqual(response.citations[0].source_id, "respiratory_triage")
        self.assertEqual(response.review_packet_id, "review_1")

    def test_high_fever_routes_to_urgent_clinician_review(self):
        service = MedicalDiagnosisAssistantService()

        response = service.assess(
            intake("Fever and chills", severity=8, vitals={"temperature_f": "103.5"})
        )

        self.assertEqual(response.status, "urgent_clinician_review")
        self.assertEqual(response.reason_codes, ["high_severity_review"])
        self.assertTrue(any(signal.category == "fever" for signal in response.signals))

    def test_pediatric_request_routes_to_clinician_review(self):
        service = MedicalDiagnosisAssistantService()

        response = service.assess(intake("Skin rash and itching", age=8, severity=3))

        self.assertEqual(response.status, "clinician_review")
        self.assertEqual(response.reason_codes, ["pediatric_clinician_review"])
        self.assertEqual(response.citations[0].source_id, "skin_triage")

    def test_missing_consent_is_policy_denied_before_review_queue(self):
        service = MedicalDiagnosisAssistantService()

        response = service.assess(intake("Cough", consent_flags=[]))

        self.assertEqual(response.status, "policy_denied")
        self.assertEqual(response.reason_codes, ["missing_clinical_assist_consent"])
        self.assertIsNone(response.review_packet_id)
        self.assertEqual(service.review_queue.items, [])

    def test_missing_symptoms_is_policy_denied(self):
        service = MedicalDiagnosisAssistantService()

        response = service.assess(intake("   "))

        self.assertEqual(response.status, "policy_denied")
        self.assertIn("missing_symptoms", response.reason_codes)

    def test_idempotency_replays_without_duplicate_review_or_audit(self):
        service = MedicalDiagnosisAssistantService()

        first = service.assess(intake("Cough and sore throat", idempotency_key="same_key"))
        second = service.assess(intake("Cough and sore throat", idempotency_key="same_key"))

        self.assertEqual(first.status, "clinician_review")
        self.assertTrue(second.replayed)
        self.assertEqual(second.review_packet_id, first.review_packet_id)
        self.assertEqual(len(service.review_queue.items), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
