"""Deterministic coding planner for the AI Coding Agent lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ChangePlan, CodingRequest, FileChange, FileContext


class CodingPlanner:
    """Create inspectable file changes from a coding request.

    Production systems may use a large language model here. This lab keeps the
    planner deterministic so the architecture is easy to test and learn.
    """

    def plan(self, request: CodingRequest, contexts: list[FileContext]) -> ChangePlan:
        """Sequence 07: propose a bounded patch plan from loaded file context."""

        changes: list[FileChange] = []
        for context in contexts:
            after, summary, destructive = self._propose_after(request.goal, context)
            if after != context.content or destructive:
                changes.append(
                    FileChange(
                        path=context.path,
                        before=context.content,
                        after=after,
                        summary=summary,
                        destructive=destructive,
                    )
                )

        review_required = any(change.destructive for change in changes)
        return ChangePlan(
            goal_summary=request.goal.strip()[:120],
            changes=changes,
            test_commands=["deterministic_static_checks"],
            review_required=review_required,
            reason_codes=["destructive_change"] if review_required else [],
        )

    def _propose_after(self, goal: str, context: FileContext) -> tuple[str, str, bool]:
        """Return proposed content, summary, and destructive flag for one file.

        Purpose: make the model-planning boundary concrete without depending on
        an external model. Each branch represents a common coding-agent task.
        """

        lowered = goal.lower()
        content = context.content

        # Destructive requests are represented as a delete patch. Policy later
        # pauses this for human review before any workspace commit can happen.
        if "delete" in lowered or "remove file" in lowered:
            return "", "Delete the requested file.", True

        # A tiny deterministic bug-fix path. Tests use this to prove that the
        # agent can propose a patch, stage it, run checks, and commit it.
        if ("fix" in lowered or "bug" in lowered or "addition" in lowered) and "return a - b" in content:
            return content.replace("return a - b", "return a + b"), "Fix addition logic.", False

        # This branch intentionally creates a failing staged workspace. Tests
        # prove that failed checks do not commit the patch.
        if "failing" in lowered or "todo_fail" in lowered:
            return f"{content.rstrip()}\n\nTODO_FAIL = True\n", "Introduce a failing marker for test demonstration.", False

        # Documentation/comment tasks add a short teaching comment near the top.
        if "comment" in lowered or "document" in lowered:
            note = "# Learning note: this file was updated by the AI coding agent lab.\n"
            return note + content, "Add an explanatory learning comment.", False

        # Default path: propose a small non-functional marker so the workflow
        # remains visible even when the goal is generic.
        marker = f"\n# AI coding agent proposed change: {goal.strip()[:80]}\n"
        return f"{content.rstrip()}{marker}", "Add a small traceable code comment.", False
