"""Typed contracts for the Automated Code Migration lab.

Comment format:
- Sequence XX: maps code to `docs/diagrams/automated-code-migration/code-calling-sequence.md`.
- Gate N: marks a migration safety control point.
- Purpose: explains why the object exists in the architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class SourceFile:
    """Sequence 01: one repository file considered for migration."""

    path: str
    content: str
    owner: str = "platform"


@dataclass(frozen=True)
class MigrationRequest:
    """Sequence 02: request to migrate a bounded set of files."""

    request_id: str
    migration_name: str
    target_files: list[str]
    idempotency_key: str
    auto_merge: bool = False


@dataclass(frozen=True)
class MigrationFinding:
    """Review finding found before merge."""

    severity: str
    code: str
    message: str
    path: str


@dataclass(frozen=True)
class MigrationChange:
    """One transformed file."""

    path: str
    before: str
    after: str
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class MigrationPlan:
    """Planned migration steps and impacted files."""

    migration_name: str
    target_files: list[str]
    steps: list[str]
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class TestResult:
    """Result of deterministic test execution."""

    name: str
    status: str
    details: str


@dataclass(frozen=True)
class MigrationResult:
    """Stable response for completed, denied, review, failed, and replayed runs."""

    request_id: str
    status: str
    plan: MigrationPlan | None
    changes: list[MigrationChange]
    findings: list[MigrationFinding]
    test_results: list[TestResult]
    reason_codes: list[str] = field(default_factory=list)
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Sequence 14: terminal migration evidence."""

    event_id: str
    request_id: str
    status: str
    changed_files: list[str]
    reason_codes: list[str]
