"""Migration planning for the Automated Code Migration lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import MigrationPlan, MigrationRequest, SourceFile


class MigrationPlanner:
    """Create a deterministic migration plan."""

    def plan(self, request: MigrationRequest, files: list[SourceFile]) -> MigrationPlan:
        """Sequence 05: plan transform and verification steps."""

        steps = [
            "inventory_old_framework_imports",
            "replace_route_decorator",
            "replace_imports",
            "run_static_review",
            "run_tests",
        ]
        missing = sorted(set(request.target_files) - {file.path for file in files})
        reasons = ["missing_file"] if missing else ["migration_plan_ready"]
        return MigrationPlan(request.migration_name, [file.path for file in files], steps, reasons)
