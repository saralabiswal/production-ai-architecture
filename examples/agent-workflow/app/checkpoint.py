"""Checkpoint and idempotency storage for Agent Workflow."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .schemas import Checkpoint, WorkflowResult


class CheckpointStore:
    """In-memory checkpoint and idempotency store for the learning MVP."""

    def __init__(self) -> None:
        """Create the in-memory result store.

        Purpose: production workflows use durable state. This MVP stores
        terminal results by idempotency key so replay behavior is visible.
        """

        self._results_by_key: dict[str, WorkflowResult] = {}

    def get_result(self, idempotency_key: str | None) -> WorkflowResult | None:
        """Sequence 03-05a: return a stored result for duplicate requests."""

        # No idempotency key means this request cannot be replay-deduplicated.
        #
        # Example:
        #   idempotency_key = None
        #   result -> keep running workflow normally
        if not idempotency_key:
            return None

        # If a previous terminal result exists for this key, return a copy with
        # `replayed=True` so the caller can see this was not a fresh execution.
        #
        # Example:
        #   first request stores result under "idem_123"
        #   second request with "idem_123" returns same run_id and replayed=True
        result = self._results_by_key.get(idempotency_key)
        if result is None:
            return None
        return replace(result, replayed=True)

    def save_result(self, idempotency_key: str | None, result: WorkflowResult) -> None:
        """Sequence 08c/12e/14f: store a terminal result for replay."""

        # Only keyed requests can be replayed. Terminal results include
        # completed, denied, and waiting-review states.
        if idempotency_key:
            self._results_by_key[idempotency_key] = result


def checkpoint(step: int, status: str, detail: str) -> Checkpoint:
    """Create a numbered checkpoint record for workflow progress."""

    # Example:
    #   checkpoint(2, "planned", "2 tool steps generated")
    #   -> Checkpoint(checkpoint_id="cp_02", ...)
    return Checkpoint(checkpoint_id=f"cp_{step:02d}", status=status, detail=detail)
