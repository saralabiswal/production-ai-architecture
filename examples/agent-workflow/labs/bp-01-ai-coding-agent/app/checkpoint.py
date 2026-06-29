"""Checkpoint and idempotency storage for the AI Coding Agent lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .schemas import Checkpoint, CodingResult


def checkpoint(index: int, status: str, detail: str) -> Checkpoint:
    """Create a human-readable checkpoint ID.

    Purpose: make the workflow path easy to inspect in tests and reading docs.
    """

    return Checkpoint(checkpoint_id=f"cp_{index:02d}", status=status, detail=detail)


class CheckpointStore:
    """In-memory terminal-result store keyed by idempotency key.

    Production coding agents must avoid applying the same patch twice when a
    client retries a request. This lab stores only terminal results, which is
    enough to teach replay behavior without adding a database.
    """

    def __init__(self) -> None:
        """Initialize an empty idempotency store."""

        self._results: dict[str, CodingResult] = {}

    def get_result(self, idempotency_key: str | None) -> CodingResult | None:
        """Sequence 03: return a previous terminal result when the key repeats."""

        # No key means the caller did not request idempotent replay.
        if not idempotency_key:
            return None

        result = self._results.get(idempotency_key)
        if result is None:
            return None

        # The original result is immutable. `replace` returns the same terminal
        # result shape with replayed=True so tests can prove no new write
        # occurred.
        return replace(result, replayed=True)

    def save_result(self, idempotency_key: str | None, result: CodingResult) -> None:
        """Sequence 14: store terminal results for future replay."""

        if idempotency_key:
            self._results[idempotency_key] = result
