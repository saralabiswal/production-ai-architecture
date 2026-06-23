# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.candidates import CandidateStore
from app.features import InMemoryFeatureStore
from app.schemas import CandidateItem, RecommendationRequest, UserFeatures
from app.service import RealTimeRecommendationService


def request(**overrides) -> RecommendationRequest:
    payload = {
        "tenant_id": "tnt_demo",
        "user_id": "usr_1",
        "request_id": "req_1",
        "surface": "home",
        "event_type": "page_view",
        "latency_budget_ms": 80,
        "limit": 3,
        "idempotency_key": "idem_1",
    }
    payload.update(overrides)
    return RecommendationRequest(**payload)


class RealTimeRecommendationLabTests(unittest.TestCase):
    def test_personalized_recommendations_prefer_interest_matches(self):
        service = RealTimeRecommendationService(
            features=InMemoryFeatureStore(
                {"usr_1": UserFeatures("usr_1", interests={"rag", "search"})}
            )
        )

        response = service.recommend(request())

        self.assertEqual(response.status, "served")
        self.assertEqual(response.recommendations[0].item_id, "vid_rag")
        self.assertIn("interest_match", response.recommendations[0].reason_codes)

    def test_blocked_and_recent_items_are_filtered_before_ranking(self):
        service = RealTimeRecommendationService(
            features=InMemoryFeatureStore(
                {
                    "usr_1": UserFeatures(
                        "usr_1",
                        interests={"ai", "platform"},
                        recent_item_ids={"vid_ai_gateway"},
                    )
                }
            )
        )

        response = service.recommend(request(limit=5))

        item_ids = [item.item_id for item in response.recommendations]
        self.assertNotIn("vid_ai_gateway", item_ids)
        self.assertNotIn("vid_blocked", item_ids)
        self.assertIn("recent_item:vid_ai_gateway", response.reason_codes)
        self.assertIn("blocked_item:vid_blocked", response.reason_codes)

    def test_age_restricted_items_are_filtered(self):
        service = RealTimeRecommendationService(
            features=InMemoryFeatureStore(
                {"usr_1": UserFeatures("usr_1", interests={"security"}, age=18)}
            )
        )

        response = service.recommend(request(limit=5))

        self.assertNotIn("vid_adult", [item.item_id for item in response.recommendations])
        self.assertIn("age_restricted:vid_adult", response.reason_codes)

    def test_low_latency_budget_uses_popular_fallback(self):
        service = RealTimeRecommendationService()

        response = service.recommend(request(latency_budget_ms=10))

        self.assertEqual(response.status, "fallback")
        self.assertEqual(response.reason_codes, ["latency_budget_too_small"])
        self.assertEqual(response.recommendations[0].reason_codes, ["popular_fallback"])

    def test_no_eligible_candidates_uses_fallback(self):
        service = RealTimeRecommendationService(
            features=InMemoryFeatureStore(
                {"usr_1": UserFeatures("usr_1", interests={"ai"}, recent_item_ids={"only"})}
            ),
            candidates=CandidateStore(
                [CandidateItem("only", "Only Item", "demo", 0.9, 0.9, {"ai"})]
            ),
        )

        response = service.recommend(request())

        self.assertEqual(response.status, "fallback")
        self.assertIn("no_eligible_candidates", response.reason_codes)

    def test_invalid_request_is_policy_denied(self):
        service = RealTimeRecommendationService()

        response = service.recommend(request(surface="unknown"))

        self.assertEqual(response.status, "policy_denied")
        self.assertEqual(response.reason_codes, ["unsupported_surface"])
        self.assertEqual(response.recommendations, [])

    def test_idempotency_replays_without_second_audit_event(self):
        service = RealTimeRecommendationService()
        req = request(idempotency_key="same_key")

        first = service.recommend(req)
        second = service.recommend(req)

        self.assertEqual(first.status, "served")
        self.assertTrue(second.replayed)
        self.assertEqual(first.audit_event_id, second.audit_event_id)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
