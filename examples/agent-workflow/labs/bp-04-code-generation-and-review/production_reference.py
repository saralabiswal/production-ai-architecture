"""Production reference sketch for Code Generation and Review.

This file is intentionally not wired into the lab tests. It shows the kind of
production boundaries that replace the in-memory MVP pieces.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class PullRequest:
    """Production pull request created from reviewed generated code."""

    repository: str
    branch: str
    url: str
    changed_files: list[str]
    required_reviewers: list[str]


class RepositoryProvider(Protocol):
    """Production boundary for repository reads and pull request creation."""

    def read_files(self, repository: str, ref: str, paths: list[str]) -> dict[str, str]:
        """Read bounded repository context."""

    def create_pull_request(
        self,
        repository: str,
        base_ref: str,
        branch_name: str,
        changes: dict[str, str],
        title: str,
        body: str,
    ) -> PullRequest:
        """Create a pull request instead of merging directly."""


class StaticAnalysisProvider(Protocol):
    """Production boundary for review scanners."""

    def scan(self, changes: dict[str, str]) -> list[dict]:
        """Return linter, security, secret, dependency, and ownership findings."""


class CiProvider(Protocol):
    """Production boundary for continuous integration checks."""

    def run_checks(self, repository: str, ref: str, changed_files: list[str]) -> list[dict]:
        """Run required checks before merge eligibility."""


# Example production control path:
#
# 1. Validate user, repository, branch, and requested target files.
# 2. Read bounded repository context.
# 3. Ask the generator model for a structured diff.
# 4. Reject oversized or unsupported generated changes.
# 5. Run static analysis, secret scanning, dependency scanning, and owner rules.
# 6. Create a pull request with generated summary, findings, and trace ID.
# 7. Run continuous integration checks in an isolated environment.
# 8. Require code-owner approval for sensitive paths.
# 9. Merge only through repository-native APIs after branch protection passes.
# 10. Write immutable audit events and store idempotency results.
