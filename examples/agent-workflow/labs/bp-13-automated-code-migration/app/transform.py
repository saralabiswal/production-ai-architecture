"""Deterministic code transforms for the migration lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import MigrationChange, MigrationPlan, SourceFile


class MigrationTransformEngine:
    """Apply a small safe migration transform."""

    def transform(self, plan: MigrationPlan, files: list[SourceFile]) -> list[MigrationChange]:
        """Sequence 06: transform selected files according to migration plan."""

        changes: list[MigrationChange] = []
        if plan.migration_name != "old_framework_to_fastapi":
            return changes

        for file in files:
            after = file.content
            after = after.replace("from old_framework import route", "from fastapi import APIRouter\nrouter = APIRouter()")
            after = after.replace("@route(", "@router.get(")
            if after != file.content:
                changes.append(
                    MigrationChange(file.path, file.content, after, ["old_framework_to_fastapi_transform"])
                )
        return changes
