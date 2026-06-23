"""In-memory workspace boundary for the AI Coding Agent lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from pathlib import PurePosixPath

from .schemas import FileChange, FileContext


class InMemoryWorkspace:
    """A safe stand-in for a Git checkout or remote coding sandbox.

    Purpose: tests can prove planning, patching, test execution, rollback, and
    idempotency without touching real files on disk.
    """

    def __init__(self, files: dict[str, str] | None = None) -> None:
        """Create a workspace with optional initial file contents."""

        self._files = {self.normalize_path(path): content for path, content in (files or {}).items()}
        self.write_count = 0

    @property
    def files(self) -> dict[str, str]:
        """Return a copy of current workspace files for inspection."""

        return dict(self._files)

    def read(self, path: str) -> FileContext:
        """Sequence 06: load one file snapshot for planning."""

        normalized = self.normalize_path(path)
        return FileContext(
            path=normalized,
            content=self._files.get(normalized, ""),
            exists=normalized in self._files,
        )

    def snapshot(self, paths: list[str]) -> list[FileContext]:
        """Sequence 06: load all requested files into explicit context objects."""

        return [self.read(path) for path in paths]

    def stage(self, changes: list[FileChange]) -> dict[str, str]:
        """Sequence 10: apply proposed changes to a staged copy.

        Purpose: tests and validators inspect the staged workspace first. The
        live workspace is not changed until `commit()` is called.
        """

        staged = dict(self._files)
        for change in changes:
            path = self.normalize_path(change.path)
            if change.destructive and change.after == "":
                staged.pop(path, None)
            else:
                staged[path] = change.after
        return staged

    def commit(self, staged_files: dict[str, str]) -> None:
        """Sequence 13: publish the staged workspace after tests pass."""

        self._files = dict(staged_files)
        self.write_count += 1

    def content(self, path: str) -> str:
        """Return current content for one file."""

        return self._files[self.normalize_path(path)]

    @staticmethod
    def normalize_path(path: str) -> str:
        """Normalize a learning-lab path to POSIX-style relative form."""

        return str(PurePosixPath(path.strip()))
