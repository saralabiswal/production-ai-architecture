"""In-memory repository for the Automated Code Migration lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import MigrationChange, SourceFile


class InMemoryRepository:
    """Repository boundary used by migration planning and merge."""

    def __init__(self, files: list[SourceFile] | None = None) -> None:
        self.files = {file.path: file for file in (files or default_files())}
        self.merge_count = 0

    def snapshot(self, paths: list[str]) -> list[SourceFile]:
        """Sequence 04: return only explicitly requested files."""

        return [self.files[path] for path in paths if path in self.files]

    def merge(self, changes: list[MigrationChange]) -> None:
        """Sequence 13: apply reviewed and tested changes."""

        for change in changes:
            original = self.files[change.path]
            self.files[change.path] = SourceFile(change.path, change.after, original.owner)
        self.merge_count += 1


def default_files() -> list[SourceFile]:
    return [
        SourceFile(
            "app/api.py",
            "from old_framework import route\n\n@route('/users')\ndef list_users():\n    return {'users': []}\n",
        ),
        SourceFile(
            "app/legacy.py",
            "from old_framework import route\n\n@route('/legacy')\ndef legacy():\n    eval('unsafe')\n",
        ),
    ]
