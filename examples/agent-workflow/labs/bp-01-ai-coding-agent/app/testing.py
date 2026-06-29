"""Deterministic test runner for staged coding-agent changes."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import TestResult


class DeterministicTestRunner:
    """Run local static checks against staged workspace content.

    Purpose: production coding agents should validate staged changes before
    committing, opening a pull request, or applying a patch to a live workspace.
    """

    def run(self, staged_files: dict[str, str], changed_paths: list[str]) -> list[TestResult]:
        """Sequence 11: validate staged files before commit."""

        failures: list[str] = []

        # Compile every staged Python file. This catches syntax errors without
        # importing code or running side effects.
        for path, content in sorted(staged_files.items()):
            if path.endswith(".py"):
                try:
                    compile(content, path, "exec")
                except SyntaxError as exc:
                    failures.append(f"{path}: syntax error at line {exc.lineno}")

        # The lab-specific failure marker gives tests a deterministic way to
        # prove rollback behavior.
        for path in changed_paths:
            if "TODO_FAIL" in staged_files.get(path, ""):
                failures.append(f"{path}: TODO_FAIL marker found")

        if failures:
            return [
                TestResult(
                    command="deterministic_static_checks",
                    status="failed",
                    output="; ".join(failures),
                )
            ]

        return [
            TestResult(
                command="deterministic_static_checks",
                status="passed",
                output=f"checked {len(staged_files)} files; changed {len(changed_paths)} files",
            )
        ]
