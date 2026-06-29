# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.repository import InMemoryCodeRepository
from app.schemas import CodeGenerationRequest
from app.service import CodeGenerationReviewService


def request(goal: str, **overrides) -> CodeGenerationRequest:
    payload = {
        "tenant_id": "tnt_demo",
        "user_id": "usr_1",
        "request_id": "req_1",
        "goal": goal,
        "target_files": ["calculator.py", "tests/test_calculator.py"],
        "idempotency_key": goal.replace(" ", "_"),
    }
    payload.update(overrides)
    return CodeGenerationRequest(**payload)


class CodeGenerationReviewLabTests(unittest.TestCase):
    def test_safe_generation_auto_merges_after_review_and_tests(self):
        repository = InMemoryCodeRepository(
            {"calculator.py": "def divide(a, b):\n    return a / b\n"}
        )
        service = CodeGenerationReviewService(repository=repository)

        result = service.run(request("add divide validation", auto_merge=True))

        self.assertEqual(result.status, "merged")
        self.assertEqual(result.findings, [])
        self.assertEqual(result.test_results[0].status, "passed")
        self.assertIn("raise ValueError", repository.content("calculator.py"))
        self.assertEqual(repository.merge_count, 1)

    def test_default_mode_returns_review_ready_without_merge(self):
        repository = InMemoryCodeRepository(
            {"calculator.py": "def divide(a, b):\n    return a / b\n"}
        )
        service = CodeGenerationReviewService(repository=repository)

        result = service.run(request("add divide validation"))

        self.assertEqual(result.status, "review_ready")
        self.assertEqual(result.findings, [])
        self.assertIn("raise ValueError", result.changes[0].after)
        self.assertNotIn("raise ValueError", repository.content("calculator.py"))
        self.assertEqual(repository.merge_count, 0)

    def test_unsafe_eval_is_denied_before_tests_or_merge(self):
        repository = InMemoryCodeRepository({"app.py": "def handle(user_input):\n    return user_input\n"})
        service = CodeGenerationReviewService(repository=repository)

        result = service.run(
            request("use eval for dynamic execution", target_files=["app.py"], auto_merge=True)
        )

        self.assertEqual(result.status, "policy_denied")
        self.assertIn("unsafe_eval", result.decision.reason_codes)
        self.assertEqual(result.test_results, [])
        self.assertEqual(repository.merge_count, 0)

    def test_source_change_without_tests_requires_human_review(self):
        repository = InMemoryCodeRepository({"app.py": "def handle():\n    return 'ok'\n"})
        service = CodeGenerationReviewService(repository=repository)

        result = service.run(
            request("add logging", target_files=["app.py"], auto_merge=True)
        )

        self.assertEqual(result.status, "needs_review")
        self.assertTrue(result.decision.review_required)
        self.assertIn("missing_test_change", result.decision.reason_codes)
        self.assertEqual(repository.merge_count, 0)

    def test_security_sensitive_file_requires_owner_review(self):
        repository = InMemoryCodeRepository({"auth.py": "def authorize(user):\n    return True\n"})
        service = CodeGenerationReviewService(repository=repository)

        result = service.run(
            request("add logging", target_files=["auth.py"], auto_merge=True)
        )

        self.assertEqual(result.status, "needs_review")
        self.assertIn("security_owner_review", result.decision.reason_codes)
        self.assertEqual(repository.merge_count, 0)

    def test_failing_generated_tests_block_merge(self):
        repository = InMemoryCodeRepository(
            {"calculator.py": "def divide(a, b):\n    return a / b\n"}
        )
        service = CodeGenerationReviewService(repository=repository)

        result = service.run(request("add failing test", auto_merge=True))

        self.assertEqual(result.status, "tests_failed")
        self.assertEqual(result.test_results[0].status, "failed")
        self.assertEqual(repository.merge_count, 0)

    def test_idempotency_replays_without_second_merge_or_audit(self):
        repository = InMemoryCodeRepository(
            {"calculator.py": "def divide(a, b):\n    return a / b\n"}
        )
        service = CodeGenerationReviewService(repository=repository)
        req = request("add divide validation", auto_merge=True, idempotency_key="same_key")

        first = service.run(req)
        second = service.run(req)

        self.assertEqual(first.status, "merged")
        self.assertTrue(second.replayed)
        self.assertEqual(second.trace_id, first.trace_id)
        self.assertEqual(repository.merge_count, 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
