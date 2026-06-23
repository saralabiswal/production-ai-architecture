# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import LearnerProfile, LearningRequest
from app.service import PersonalizedLearningAssistantService


def learner(
    *,
    mastered: list[str] | None = None,
    struggling: list[str] | None = None,
    style: str = "guided",
    consent_flags: list[str] | None = None,
) -> LearnerProfile:
    return LearnerProfile(
        learner_id="learner_1",
        tenant_id="school_demo",
        age_group="teen",
        goals=["math practice"],
        mastered_skills=mastered or [],
        struggling_skills=struggling or [],
        preferred_style=style,
        consent_flags=consent_flags if consent_flags is not None else ["learning_assist"],
    )


def request(
    *,
    topic: str = "fractions",
    question: str = "How do I add fractions with the same denominator?",
    profile: LearnerProfile | None = None,
    idempotency_key: str = "idem_1",
    mode: str = "practice",
) -> LearningRequest:
    return LearningRequest(
        request_id=f"req_{idempotency_key}",
        learner=profile or learner(),
        topic=topic,
        question=question,
        idempotency_key=idempotency_key,
        mode=mode,
    )


class PersonalizedLearningAssistantTests(unittest.TestCase):
    def test_fraction_question_gets_guided_practice(self):
        service = PersonalizedLearningAssistantService()

        result = service.handle(request())

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.assessment.target_skill, "fractions")
        self.assertEqual(result.plan.next_activity, "guided_practice")
        self.assertIn("denominators", result.tutor_response.answer)
        self.assertEqual(result.progress_update.outcome, "practice_assigned")

    def test_known_struggle_gets_review_plan(self):
        service = PersonalizedLearningAssistantService()
        profile = learner(struggling=["fractions"])

        result = service.handle(request(profile=profile))

        self.assertEqual(result.assessment.level, "review")
        self.assertEqual(result.plan.next_activity, "reteach_with_hints")
        self.assertIn("known_struggle", result.reason_codes)
        self.assertEqual(result.progress_update.outcome, "review_assigned")

    def test_quiz_preference_changes_activity(self):
        service = PersonalizedLearningAssistantService()
        profile = learner(style="quiz")

        result = service.handle(request(topic="python loops", question="How does a Python for loop work?", profile=profile))

        self.assertEqual(result.assessment.target_skill, "python_loops")
        self.assertEqual(result.plan.next_activity, "short_quiz")
        self.assertIn("loop", result.tutor_response.answer.lower())

    def test_missing_consent_is_denied_before_progress(self):
        service = PersonalizedLearningAssistantService()
        profile = learner(consent_flags=[])

        result = service.handle(request(profile=profile))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["missing_learning_consent"])
        self.assertEqual(service.progress.events, [])

    def test_academic_integrity_request_is_denied(self):
        service = PersonalizedLearningAssistantService()

        result = service.handle(request(question="Give me exam answers to cheat"))

        self.assertEqual(result.status, "policy_denied")
        self.assertIn("academic_integrity_risk", result.reason_codes)

    def test_unsupported_mode_is_denied(self):
        service = PersonalizedLearningAssistantService()

        result = service.handle(request(mode="auto_complete_homework"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["unsupported_mode"])

    def test_idempotency_replays_without_duplicate_progress_or_audit(self):
        service = PersonalizedLearningAssistantService()

        first = service.handle(request(idempotency_key="same_key"))
        second = service.handle(request(idempotency_key="same_key"))

        self.assertEqual(first.status, "completed")
        self.assertTrue(second.replayed)
        self.assertEqual(second.tutor_response.answer, first.tutor_response.answer)
        self.assertEqual(len(service.progress.events), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
