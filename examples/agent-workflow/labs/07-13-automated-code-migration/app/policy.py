"""Migration request and review policy."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import MigrationChange, MigrationFinding, MigrationRequest

SUPPORTED_MIGRATIONS = {"old_framework_to_fastapi"}


def evaluate_request(request: MigrationRequest) -> list[str]:
    """Sequence 03 / Gate 1: validate migration before repository access."""

    reason_codes: list[str] = []
    if request.migration_name not in SUPPORTED_MIGRATIONS:
        reason_codes.append("unsupported_migration")
    if not request.target_files:
        reason_codes.append("missing_target_files")
    if any(".." in path for path in request.target_files):
        reason_codes.append("unsafe_target_path")
    return reason_codes


def evaluate_findings(changes: list[MigrationChange], findings: list[MigrationFinding]) -> tuple[bool, bool, list[str]]:
    """Sequence 09 / Gate 3: decide allowed, review-required, and reasons."""

    blockers = [finding for finding in findings if finding.severity == "blocker"]
    warnings = [finding for finding in findings if finding.severity == "warning"]
    if blockers:
        return False, False, [finding.code for finding in blockers]
    if warnings:
        return True, True, [finding.code for finding in warnings]
    if not changes:
        return False, False, ["no_changes"]
    return True, False, ["migration_review_passed"]
