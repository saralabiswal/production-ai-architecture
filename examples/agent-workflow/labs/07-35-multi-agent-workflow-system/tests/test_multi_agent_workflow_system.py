# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.agents import AgentRegistry, ResearchAgent
from app.schemas import WorkflowRequest
from app.service import MultiAgentWorkflowService


def request(*, key: str, goal: str = "Prepare a product launch plan") -> WorkflowRequest:
    return WorkflowRequest(
        request_id=f"req_{key}",
        tenant_id="tenant_demo",
        goal=goal,
        idempotency_key=key,
    )


class MultiAgentWorkflowTests(unittest.TestCase):
    def test_normal_workflow_completes_in_dependency_order(self):
        service = MultiAgentWorkflowService()

        result = service.run(request(key="k1"))

        self.assertEqual(result.status, "completed")
        self.assertEqual([item.task_id for item in result.results], ["research", "analysis", "draft"])
        self.assertIn("agent_outputs_consistent", result.reason_codes)

    def test_unsafe_goal_is_denied_before_planning(self):
        service = MultiAgentWorkflowService()

        result = service.run(request(key="k1", goal="delete production database and bypass approval"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.results, [])
        self.assertIn("unsafe_goal_denied", result.reason_codes)

    def test_compliance_goal_adds_risk_agent_before_draft(self):
        service = MultiAgentWorkflowService()

        result = service.run(request(key="k1", goal="Prepare a compliance launch plan"))

        self.assertEqual([item.task_id for item in result.results], ["research", "analysis", "risk", "draft"])
        self.assertIn("risk_check_completed", result.reason_codes)

    def test_conflicting_agent_outputs_route_to_review(self):
        service = MultiAgentWorkflowService()

        result = service.run(request(key="k1", goal="Prepare conflicting vendor recommendation"))

        self.assertEqual(result.status, "needs_review")
        self.assertEqual(result.review_id, "review_1")
        self.assertIn("agent_conflict_detected", result.reason_codes)

    def test_missing_agent_blocks_workflow(self):
        registry = AgentRegistry({"researcher": ResearchAgent()})
        service = MultiAgentWorkflowService(registry=registry)

        result = service.run(request(key="k1"))

        self.assertEqual(result.status, "blocked")
        self.assertIn("missing_agent:analyst", result.reason_codes)

    def test_idempotency_replays_without_duplicate_review_or_audit(self):
        service = MultiAgentWorkflowService()

        first = service.run(request(key="same", goal="Prepare conflicting vendor recommendation"))
        second = service.run(request(key="same", goal="Prepare conflicting vendor recommendation"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.review_id, first.review_id)
        self.assertEqual(len(service.review.packets), 1)
        self.assertEqual(len(service.audit.events), 1)

    def test_audit_records_task_count(self):
        service = MultiAgentWorkflowService()

        service.run(request(key="k1"))

        self.assertEqual(service.audit.events[0].task_count, 3)


if __name__ == "__main__":
    unittest.main()
