"""Static review checks for generated code."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import GeneratedChange, ReviewFinding


FORBIDDEN_PATTERNS = {
    "eval(": "unsafe_eval",
    "exec(": "unsafe_exec",
    "api_key": "secret_like_literal",
    "password =": "secret_like_literal",
}


class StaticCodeReviewer:
    """Review generated changes before tests or merge.

    Purpose: generated code is untrusted until deterministic review checks pass.
    This class models simple static review findings that a production system
    would replace with linters, security scanners, dependency scanners, and
    ownership checks.
    """

    def review(self, changes: list[GeneratedChange]) -> list[ReviewFinding]:
        """Sequence 06: return findings for generated changes."""

        findings: list[ReviewFinding] = []
        changed_paths = {change.path for change in changes}
        has_test_change = any(path.startswith("tests/") or "/test_" in path for path in changed_paths)

        for change in changes:
            lowered = change.after.lower()

            # Gate 2: blockers represent generated code that must not proceed to
            # tests or merge without remediation.
            for pattern, code in FORBIDDEN_PATTERNS.items():
                if pattern in lowered:
                    findings.append(
                        ReviewFinding(
                            severity="blocker",
                            code=code,
                            message=f"Generated code contains forbidden pattern `{pattern}`.",
                            path=change.path,
                        )
                    )

            if change.after == "":
                findings.append(
                    ReviewFinding(
                        severity="blocker",
                        code="destructive_delete",
                        message="Generated change deletes file content.",
                        path=change.path,
                    )
                )

            # Gate 3: auth and security files require a human security review
            # even when no forbidden pattern is found.
            if "auth" in change.path or "security" in change.path:
                findings.append(
                    ReviewFinding(
                        severity="warning",
                        code="security_owner_review",
                        message="Security-sensitive file requires owner review.",
                        path=change.path,
                    )
                )

            # Gate 4: source changes without tests are allowed to be reviewed,
            # but not auto-merged.
            if (
                not has_test_change
                and not change.path.startswith("tests/")
                and change.path.endswith(".py")
                and change.after != change.before
            ):
                findings.append(
                    ReviewFinding(
                        severity="warning",
                        code="missing_test_change",
                        message="Generated source change has no matching test change.",
                        path=change.path,
                    )
                )

        return findings
