"""Deterministic code generator for the Code Generation and Review lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import CodeGenerationRequest, FileSnapshot, GeneratedChange


class DeterministicCodeGenerator:
    """Create inspectable code changes from a request.

    Purpose: stand in for a Large Language Model while keeping behavior
    repeatable. Production systems can replace this with a provider adapter, but
    generated code must still pass review, policy, tests, and merge gates.
    """

    def generate(
        self,
        request: CodeGenerationRequest,
        snapshots: list[FileSnapshot],
    ) -> list[GeneratedChange]:
        """Sequence 05: produce generated changes before review."""

        goal = request.goal.lower()

        # Scenario: safe code generation with a matching unit test.
        if "divide" in goal and "validation" in goal:
            source = self._snapshot(snapshots, "calculator.py")
            test = self._snapshot(snapshots, "tests/test_calculator.py")
            return [
                GeneratedChange(
                    path="calculator.py",
                    before=source.content,
                    after=(
                        "def divide(a, b):\n"
                        "    if b == 0:\n"
                        "        raise ValueError(\"division by zero\")\n"
                        "    return a / b\n"
                    ),
                    summary="Add divide-by-zero validation.",
                    risk_tags=["source_change"],
                ),
                GeneratedChange(
                    path="tests/test_calculator.py",
                    before=test.content,
                    after=(
                        "import unittest\n"
                        "from calculator import divide\n\n"
                        "class CalculatorTests(unittest.TestCase):\n"
                        "    def test_divide_by_zero_raises(self):\n"
                        "        with self.assertRaises(ValueError):\n"
                        "            divide(1, 0)\n"
                    ),
                    summary="Add unit coverage for divide-by-zero behavior.",
                    risk_tags=["test_change"],
                ),
            ]

        # Scenario: generated code contains an unsafe pattern. The static review
        # gate should catch this before tests or merge.
        if "eval" in goal:
            source = snapshots[0]
            return [
                GeneratedChange(
                    path=source.path,
                    before=source.content,
                    after=f"{source.content}\nresult = eval(user_input)\n",
                    summary="Add generated dynamic evaluation.",
                    risk_tags=["source_change"],
                )
            ]

        # Scenario: generated code changes production logic but does not add a
        # test. That is not always unsafe, but it should require human review.
        if "logging" in goal:
            source = snapshots[0]
            return [
                GeneratedChange(
                    path=source.path,
                    before=source.content,
                    after="import logging\n" + source.content + "\nlogging.info(\"handled request\")\n",
                    summary="Add request logging.",
                    risk_tags=["source_change"],
                )
            ]

        # Scenario: generated tests fail. This teaches that passing static review
        # is not enough to merge.
        if "failing test" in goal:
            source = self._snapshot(snapshots, "calculator.py")
            test = self._snapshot(snapshots, "tests/test_calculator.py")
            return [
                GeneratedChange(
                    path="calculator.py",
                    before=source.content,
                    after=source.content,
                    summary="Keep source unchanged.",
                    risk_tags=[],
                ),
                GeneratedChange(
                    path="tests/test_calculator.py",
                    before=test.content,
                    after="def test_generated_failure():\n    assert False  # TODO_FAIL\n",
                    summary="Add generated failing test.",
                    risk_tags=["test_change"],
                ),
            ]

        # Default scenario: propose a small source-only change so review policy
        # behavior remains visible.
        source = snapshots[0]
        return [
            GeneratedChange(
                path=source.path,
                before=source.content,
                after=f"{source.content}\n# generated change: {request.goal}\n",
                summary="Add a generated source change.",
                risk_tags=["source_change"],
            )
        ]

    def _snapshot(self, snapshots: list[FileSnapshot], path: str) -> FileSnapshot:
        """Return a matching snapshot or an empty one for a new file."""

        for snapshot in snapshots:
            if snapshot.path == path:
                return snapshot
        return FileSnapshot(path=path, content="")
