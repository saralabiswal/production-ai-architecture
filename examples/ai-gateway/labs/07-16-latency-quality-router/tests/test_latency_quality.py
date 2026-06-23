"""Behavior tests for the Latency Quality Router learning example.

Read these tests after `LatencyQualityService.handle()`.

Learning format:
- Setup: create a request/config condition that exercises one route branch.
- Exercise: call `service.handle(request, headers)`.
- Assert: verify status, profile, route, cache, fallback, validation, or audit.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import sys
import unittest
from pathlib import Path

EXAMPLE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXAMPLE_ROOT))

from app.config import default_config
from app.providers.mock import MockLatencyProvider
from app.schemas import Constraints, LatencyQualityRequest, RiskContext, TaskInput
from app.service import LatencyQualityService


def headers(scopes: str = "ai-routing:execute", tenant_id: str = "tnt_demo") -> dict[str, str]:
    """Build HTTP-style headers for `resolve_identity()`."""

    return {
        "Authorization": "Bearer test-token",
        "X-Tenant-Id": tenant_id,
        "X-App-Id": "support-console",
        "X-Scopes": scopes,
    }


def request(
    *,
    request_id: str = "req_1",
    tenant_id: str = "tnt_demo",
    task_type: str = "grounded_answer",
    content: str = "What is the refund window for enterprise support?",
    latency_budget_ms: int = 6000,
    quality_tier: str = "premium",
    allow_degraded: bool = True,
    cache_mode: str = "none",
    risk_tier: str = "medium",
    data_classification: str = "internal",
) -> LatencyQualityRequest:
    """Build a typed request with test-friendly defaults."""

    return LatencyQualityRequest(
        tenant_id=tenant_id,
        user_id="usr_1",
        request_id=request_id,
        task=TaskInput(type=task_type, content=content, source_refs=["kb://refund-policy"]),
        constraints=Constraints(
            latency_budget_ms=latency_budget_ms,
            quality_tier=quality_tier,
            allow_degraded=allow_degraded,
            cache_mode=cache_mode,
        ),
        risk=RiskContext(tier=risk_tier, data_classification=data_classification),
    )


def service() -> LatencyQualityService:
    """Create an isolated service instance for each test."""

    config = default_config()
    providers = {
        "mock-fast": MockLatencyProvider("mock-fast"),
        "mock-standard": MockLatencyProvider("mock-standard"),
        "mock-quality": MockLatencyProvider("mock-quality"),
    }
    return LatencyQualityService(config=config, providers=providers)


class LatencyQualityServiceTests(unittest.TestCase):
    """Core service-level tests for latency-quality route branches."""

    def test_fast_classification_uses_interactive_fast_profile(self):
        """Gate 2: low-risk classification uses the fast route without retrieval."""

        router = service()
        req = request(
            task_type="classification",
            content="Classify this support message.",
            latency_budget_ms=300,
            quality_tier="fast",
            risk_tier="low",
        )

        response = router.handle(req, headers())

        self.assertEqual(response.status, "completed")
        self.assertEqual(response.route_decision.profile_id, "interactive_fast")
        self.assertEqual(response.route_decision.model_route, "fast-small")
        self.assertEqual(response.route_decision.retrieval_top_k, 0)
        self.assertEqual(router.providers["mock-fast"].call_count, 1)

    def test_grounded_answer_uses_retrieval_and_citation_validation(self):
        """Gate 6: grounded routes must retrieve context and validate citations."""

        router = service()

        response = router.handle(request(), headers())

        self.assertEqual(response.status, "completed")
        self.assertEqual(response.route_decision.profile_id, "grounded_quality")
        self.assertGreater(response.route_decision.retrieval_top_k, 0)
        self.assertTrue(response.quality.citations_required)
        self.assertTrue(response.quality.grounding_checked)
        self.assertIn("refund_policy#1", response.output["citations"])

    def test_cache_hit_skips_provider_call(self):
        """Gate 5: same tenant/app/profile/model/policy key returns from cache."""

        router = service()
        req = request(request_id="req_cache", cache_mode="read_write")

        first = router.handle(req, headers())
        second = router.handle(req, headers())

        self.assertEqual(first.status, "completed")
        self.assertEqual(second.status, "completed")
        self.assertTrue(second.cached)
        self.assertEqual(router.providers["mock-quality"].call_count, 1)

    def test_tight_latency_budget_degrades_quality_depth(self):
        """Gate 3: tight budget skips optional retrieval and marks degraded."""

        router = service()
        req = request(latency_budget_ms=800, cache_mode="none", allow_degraded=True)

        response = router.handle(req, headers())

        self.assertEqual(response.status, "degraded")
        self.assertEqual(response.route_decision.model_route, "fast-small")
        self.assertEqual(response.route_decision.retrieval_top_k, 0)
        self.assertEqual(response.degraded_reason, "latency_budget_reduced_quality")
        self.assertIn("retrieval_skipped_latency_budget", response.route_decision.reason_codes)

    def test_high_risk_request_routes_to_review_before_provider(self):
        """Gate 1: high-risk content pauses before provider execution."""

        router = service()
        req = request(content="Provide medical diagnosis advice for symptoms.")

        response = router.handle(req, headers())

        self.assertEqual(response.status, "waiting_review")
        self.assertTrue(response.policy_decision.review_required)
        self.assertEqual(router.providers["mock-quality"].call_count, 0)
        self.assertEqual(len(router.audit_log.events), 1)

    def test_provider_timeout_uses_fallback_when_degraded_allowed(self):
        """Gate 6: primary timeout can use route-approved fallback."""

        router = service()
        req = request(content="simulate-provider-timeout refund policy answer")

        response = router.handle(req, headers())

        self.assertEqual(response.status, "degraded")
        self.assertEqual(response.route_decision.model_route, "standard-general")
        self.assertEqual(response.degraded_reason, "primary_provider_timeout")
        self.assertEqual(router.providers["mock-quality"].call_count, 1)
        self.assertEqual(router.providers["mock-standard"].call_count, 1)

    def test_validation_failure_does_not_return_unsafe_output(self):
        """Gate 6: missing citations fail instead of silently returning text."""

        router = service()
        req = request(content="unsupported-claim refund policy answer")

        response = router.handle(req, headers())

        self.assertEqual(response.status, "failed")
        self.assertIn("missing_citations", response.policy_decision.reason_codes)
        self.assertEqual(len(router.audit_log.events), 1)

    def test_policy_denial_stops_before_provider_call(self):
        """Gate 1: missing scope denies before route and provider work."""

        router = service()

        response = router.handle(request(), headers(scopes=""))

        self.assertEqual(response.status, "policy_denied")
        self.assertIn("missing_required_scope", response.policy_decision.reason_codes)
        self.assertEqual(router.providers["mock-quality"].call_count, 0)
        self.assertEqual(len(router.audit_log.events), 1)

    def test_regulated_data_requires_allowed_tenant(self):
        """Gate 1: data classification policy blocks unapproved tenants."""

        router = service()
        req = request(data_classification="regulated")

        response = router.handle(req, headers())

        self.assertEqual(response.status, "policy_denied")
        self.assertIn("data_classification_not_allowed", response.policy_decision.reason_codes)
        self.assertEqual(router.providers["mock-quality"].call_count, 0)


if __name__ == "__main__":
    unittest.main()
