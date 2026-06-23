# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.repository import InMemoryRepository
from app.schemas import MigrationRequest, SourceFile
from app.service import AutomatedCodeMigrationService


def request(*, files=None, auto_merge=False, migration="old_framework_to_fastapi", key="idem_1"):
    return MigrationRequest(
        request_id=f"req_{key}",
        migration_name=migration,
        target_files=files or ["app/api.py"],
        idempotency_key=key,
        auto_merge=auto_merge,
    )


class AutomatedCodeMigrationTests(unittest.TestCase):
    def test_generates_review_ready_change_without_auto_merge(self):
        service = AutomatedCodeMigrationService()

        result = service.run(request())

        self.assertEqual(result.status, "review_ready")
        self.assertEqual(result.changes[0].path, "app/api.py")
        self.assertIn("from fastapi import APIRouter", result.changes[0].after)
        self.assertEqual(service.repository.merge_count, 0)

    def test_auto_merge_runs_tests_and_merges(self):
        service = AutomatedCodeMigrationService()

        result = service.run(request(auto_merge=True))

        self.assertEqual(result.status, "merged")
        self.assertEqual(result.test_results[0].status, "passed")
        self.assertEqual(service.repository.merge_count, 1)

    def test_unsafe_eval_blocks_migration(self):
        service = AutomatedCodeMigrationService()

        result = service.run(request(files=["app/legacy.py"]))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.findings[0].code, "unsafe_eval")

    def test_unsupported_migration_is_denied(self):
        service = AutomatedCodeMigrationService()

        result = service.run(request(migration="python2_to_python3"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["unsupported_migration"])

    def test_no_changes_is_denied(self):
        repo = InMemoryRepository([SourceFile("app/plain.py", "def ok():\n    return True\n")])
        service = AutomatedCodeMigrationService(repository=repo)

        result = service.run(request(files=["app/plain.py"]))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["no_changes"])

    def test_missing_file_records_plan_reason(self):
        service = AutomatedCodeMigrationService()

        result = service.run(request(files=["app/missing.py"]))

        self.assertEqual(result.status, "policy_denied")
        self.assertIn("missing_file", result.plan.reason_codes)

    def test_idempotency_replays_without_duplicate_merge_or_audit(self):
        service = AutomatedCodeMigrationService()

        first = service.run(request(auto_merge=True, key="same_key"))
        second = service.run(request(auto_merge=True, key="same_key"))

        self.assertEqual(first.status, "merged")
        self.assertTrue(second.replayed)
        self.assertEqual(service.repository.merge_count, 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
