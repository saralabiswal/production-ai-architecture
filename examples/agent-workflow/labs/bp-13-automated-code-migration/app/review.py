"""Static migration review."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import MigrationChange, MigrationFinding


class MigrationReviewer:
    """Review transformed files before tests or merge."""

    def review(self, changes: list[MigrationChange]) -> list[MigrationFinding]:
        """Sequence 07: find blocker and warning patterns."""

        findings: list[MigrationFinding] = []
        for change in changes:
            if "eval(" in change.after:
                findings.append(
                    MigrationFinding("blocker", "unsafe_eval", "Unsafe eval remains after migration.", change.path)
                )
            if "old_framework" in change.after:
                findings.append(
                    MigrationFinding("warning", "legacy_import_remaining", "Legacy import remains.", change.path)
                )
        return findings
