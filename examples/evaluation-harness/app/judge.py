"""Judge adapter boundary for the Evaluation Harness example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol

from .schemas import CandidateOutput, EvaluationCase


class JudgeAdapter(Protocol):
    """Adapter boundary for future Large Language Model judge or human labels."""

    def judge(self, case: EvaluationCase, output: CandidateOutput) -> dict[str, object]:
        """Sequence 05-06: return judge metadata for one case/output pair."""

        ...


class NoopJudge:
    """Default judge adapter used when no model-based judge is configured."""

    def judge(self, case: EvaluationCase, output: CandidateOutput) -> dict[str, object]:
        """Return explicit metadata showing no external judge is configured."""

        # The harness always calls a judge adapter, even when no model judge is
        # configured. That keeps the extension point visible in reports.
        #
        # Example verdict:
        #   configured=False
        #   score=None
        #   deterministic checks still decide pass/fail
        return {
            "configured": False,
            "score": None,
            "reason": "no judge configured; deterministic checks only",
        }
