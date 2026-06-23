"""Behavior tests for the AI Coding Agent learning lab.

Read these tests after `CodingAgentService.run()`.

Learning format:
- Setup: create an in-memory workspace and a focused coding request.
- Exercise: call `service.run(request)`.
- Assert: verify policy, patch proposal, staging, tests, commit, or replay.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import CodingRequest
from app.service import CodingAgentService
from app.workspace import InMemoryWorkspace


def request(goal: str, **overrides) -> CodingRequest:
    """Build a typed `CodingRequest` with test-friendly defaults.

    Purpose: each test changes only the fields relevant to the behavior under
    inspection, such as `auto_apply`, `target_files`, or `idempotency_key`.
    """

    payload = {
        "tenant_id": "tnt_demo",
        "user_id": "usr_1",
        "request_id": "req_1",
        "goal": goal,
        "target_files": ["calculator.py"],
    }
    payload.update(overrides)
    return CodingRequest(**payload)


class AiCodingAgentLabTests(unittest.TestCase):
    """Core service-level tests for coding-agent control gates."""

    def test_auto_apply_fix_bug_updates_workspace_after_tests_pass(self):
        """Gate 5: safe auto-apply commits only after staged checks pass."""

        workspace = InMemoryWorkspace({"calculator.py": "def add(a, b):\n    return a - b\n"})
        service = CodingAgentService(workspace=workspace)

        result = service.run(request("fix the addition bug", auto_apply=True))

        self.assertEqual(result.status, "completed")
        self.assertIn("return a + b", workspace.content("calculator.py"))
        self.assertEqual(result.test_results[0].status, "passed")
        self.assertEqual(workspace.write_count, 1)

    def test_default_mode_proposes_patch_without_workspace_write(self):
        """Gate 4: default mode returns a proposed patch without writing files."""

        workspace = InMemoryWorkspace({"calculator.py": "def add(a, b):\n    return a - b\n"})
        service = CodingAgentService(workspace=workspace)

        result = service.run(request("fix the addition bug"))

        self.assertEqual(result.status, "patch_proposed")
        self.assertIn("return a + b", result.plan.changes[0].after)
        self.assertIn("return a - b", workspace.content("calculator.py"))
        self.assertEqual(workspace.write_count, 0)

    def test_forbidden_path_is_denied_before_workspace_context_loading(self):
        """Gate 1: sensitive file paths are denied before context loading."""

        workspace = InMemoryWorkspace({".env": "TOKEN=secret"})
        service = CodingAgentService(workspace=workspace)

        result = service.run(
            request("read credentials", target_files=[".env"], auto_apply=True)
        )

        self.assertEqual(result.status, "policy_denied")
        self.assertIn("forbidden_path:.env", result.policy_decision.reason_codes)
        self.assertIsNone(result.plan)
        self.assertEqual(workspace.write_count, 0)

    def test_destructive_change_waits_for_human_review(self):
        """Gate 3: destructive changes return a review state before staging."""

        workspace = InMemoryWorkspace({"old_module.py": "VALUE = 1\n"})
        service = CodingAgentService(workspace=workspace)

        result = service.run(
            request("delete this unused file", target_files=["old_module.py"], auto_apply=True)
        )

        self.assertEqual(result.status, "waiting_review")
        self.assertTrue(result.policy_decision.review_required)
        self.assertTrue(result.plan.changes[0].destructive)
        self.assertIn("old_module.py", workspace.files)
        self.assertEqual(workspace.write_count, 0)

    def test_failed_staged_tests_do_not_commit_patch(self):
        """Gate 5: failed staged checks block workspace commits."""

        workspace = InMemoryWorkspace({"calculator.py": "def add(a, b):\n    return a + b\n"})
        service = CodingAgentService(workspace=workspace)

        result = service.run(request("introduce failing change", auto_apply=True))

        self.assertEqual(result.status, "tests_failed")
        self.assertIn("TODO_FAIL", result.test_results[0].output)
        self.assertNotIn("TODO_FAIL", workspace.content("calculator.py"))
        self.assertEqual(workspace.write_count, 0)

    def test_idempotency_replays_without_second_workspace_write(self):
        """Gate 0: repeated idempotency keys replay without another write."""

        workspace = InMemoryWorkspace({"calculator.py": "def add(a, b):\n    return a - b\n"})
        service = CodingAgentService(workspace=workspace)
        req = request("fix the addition bug", auto_apply=True, idempotency_key="idem_123")

        first = service.run(req)
        second = service.run(req)

        self.assertEqual(first.status, "completed")
        self.assertEqual(second.status, "completed")
        self.assertEqual(first.run_id, second.run_id)
        self.assertTrue(second.replayed)
        self.assertEqual(workspace.write_count, 1)


if __name__ == "__main__":
    unittest.main()
