"""Deterministic test runner for generated code changes."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import GeneratedChange, TestResult


class DeterministicTestRunner:
    """Run simple checks over staged generated changes.

    Purpose: show that static review and tests are different gates. A change can
    pass static review and still fail tests.
    """

    def run(self, changes: list[GeneratedChange]) -> list[TestResult]:
        """Sequence 12: run deterministic checks before merge."""

        combined = "\n".join(change.after for change in changes)

        if "TODO_FAIL" in combined or "assert False" in combined:
            return [
                TestResult(
                    name="unit",
                    status="failed",
                    output="Generated tests failed because TODO_FAIL was present.",
                )
            ]

        return [TestResult(name="unit", status="passed", output="All deterministic checks passed.")]
