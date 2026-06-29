# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import JobCriteria, ResumeProfile, ScreeningRequest
from app.service import ResumeScreeningService


def job() -> JobCriteria:
    return JobCriteria(
        role_id="backend_engineer",
        required_skills=["python", "api"],
        preferred_skills=["aws", "fastapi"],
        minimum_years_experience=4,
    )


def request(
    *,
    key: str,
    candidate: str = "cand_1",
    skills: list[str] | None = None,
    years: int = 5,
    education: str = "BS Computer Science",
    protected: dict[str, str] | None = None,
) -> ScreeningRequest:
    return ScreeningRequest(
        request_id=f"req_{key}",
        tenant_id="tenant_demo",
        job=job(),
        resume=ResumeProfile(
            candidate_id=candidate,
            skills=skills or ["Python", "API", "AWS", "FastAPI"],
            years_experience=years,
            education=education,
            work_summary="Built backend services and platform APIs.",
            protected_attributes=protected or {},
        ),
        idempotency_key=key,
    )


class ResumeScreeningTests(unittest.TestCase):
    def test_strong_candidate_is_shortlisted(self):
        service = ResumeScreeningService()

        result = service.screen(request(key="k1"))

        self.assertEqual(result.status, "shortlisted")
        self.assertGreaterEqual(result.score, 80)
        self.assertIn("shortlist_threshold_met", result.reason_codes)

    def test_missing_required_skill_is_rejected(self):
        service = ResumeScreeningService()

        result = service.screen(request(key="k1", skills=["python", "aws", "fastapi"]))

        self.assertEqual(result.status, "rejected")
        self.assertIn("missing_required_skill:api", result.reason_codes)
        self.assertIn("missing_required_gate", result.reason_codes)

    def test_borderline_candidate_routes_to_review(self):
        service = ResumeScreeningService()

        result = service.screen(request(key="k1", skills=["python", "api"], years=2, education=""))

        self.assertEqual(result.status, "needs_review")
        self.assertEqual(result.review_id, "review_1")
        self.assertIn("borderline_score_review", result.reason_codes)

    def test_protected_attributes_are_redacted_before_scoring(self):
        service = ResumeScreeningService()

        with_attribute = service.screen(request(key="k1", protected={"age": "55"}))
        without_attribute = service.screen(request(key="k2"))

        self.assertEqual(with_attribute.score, without_attribute.score)
        self.assertEqual(with_attribute.status, "shortlisted")
        self.assertIn("protected_attributes_redacted", with_attribute.reason_codes)

    def test_low_score_without_required_skills_is_rejected(self):
        service = ResumeScreeningService()

        result = service.screen(request(key="k1", skills=["excel"], years=1, education=""))

        self.assertEqual(result.status, "rejected")
        self.assertLess(result.score, 55)

    def test_idempotency_replays_without_duplicate_review_or_audit(self):
        service = ResumeScreeningService()

        first = service.screen(request(key="same", skills=["python", "api"], years=2, education=""))
        second = service.screen(request(key="same", skills=["python", "api"], years=2, education=""))

        self.assertTrue(second.replayed)
        self.assertEqual(second.review_id, first.review_id)
        self.assertEqual(len(service.review.packets), 1)
        self.assertEqual(len(service.audit.events), 1)

    def test_batch_preserves_candidate_order(self):
        service = ResumeScreeningService()

        results = service.screen_batch(
            [
                request(key="a", candidate="cand_a"),
                request(key="b", candidate="cand_b", skills=["python"]),
            ]
        )

        self.assertEqual([result.candidate_id for result in results], ["cand_a", "cand_b"])


if __name__ == "__main__":
    unittest.main()
