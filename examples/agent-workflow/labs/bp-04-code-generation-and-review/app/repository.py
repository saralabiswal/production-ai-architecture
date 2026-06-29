"""In-memory repository for the Code Generation and Review lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import FileSnapshot, GeneratedChange


class InMemoryCodeRepository:
    """Small repository boundary used by tests and the service.

    Purpose: make repository reads and merges visible without depending on Git.
    Production systems would use branches, commits, pull requests, merge checks,
    and repository permissions.
    """

    def __init__(
        self,
        files: dict[str, str] | None = None,
        owners: dict[str, str] | None = None,
    ) -> None:
        """Create a repository with optional file contents and owner metadata."""

        self.files = dict(files or {})
        self.owners = dict(owners or {})
        self.merge_count = 0

    def snapshot(self, paths: list[str]) -> list[FileSnapshot]:
        """Sequence 04: load explicit file context for target files."""

        snapshots: list[FileSnapshot] = []
        for path in paths:
            snapshots.append(
                FileSnapshot(
                    path=path,
                    content=self.files.get(path, ""),
                    owner_team=self.owners.get(path, "application"),
                    language="python" if path.endswith(".py") else "text",
                )
            )
        return snapshots

    def merge(self, changes: list[GeneratedChange]) -> None:
        """Sequence 14: write reviewed and tested changes into the repository."""

        for change in changes:
            self.files[change.path] = change.after
        self.merge_count += 1

    def content(self, path: str) -> str:
        """Return current file content for tests."""

        return self.files.get(path, "")
