"""Deterministic tests for migrated code."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import MigrationChange, TestResult


class MigrationTestRunner:
    """Run simple verification tests against transformed code."""

    def run(self, changes: list[MigrationChange]) -> list[TestResult]:
        """Sequence 11: test migrated files before merge."""

        if any("router = APIRouter()" not in change.after for change in changes):
            return [TestResult("migration_import_check", "failed", "APIRouter setup missing")]
        if any("@router.get(" not in change.after for change in changes):
            return [TestResult("route_decorator_check", "failed", "route decorator was not migrated")]
        return [TestResult("migration_smoke", "passed", "migrated imports and route decorators found")]
