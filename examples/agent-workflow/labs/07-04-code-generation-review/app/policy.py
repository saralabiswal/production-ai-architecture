"""Policy checks for code generation and review."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import CodeGenerationRequest, GeneratedChange, ReviewDecision, ReviewFinding


FORBIDDEN_PATH_PREFIXES = (".env", "secrets/", "private_keys/")


def evaluate_request(request: CodeGenerationRequest) -> ReviewDecision:
    """Sequence 03: evaluate request before repository context is loaded."""

    reason_codes: list[str] = []

    if not request.goal.strip():
        reason_codes.append("empty_goal")

    if not request.target_files:
        reason_codes.append("missing_target_files")

    for path in request.target_files:
        if path.startswith(FORBIDDEN_PATH_PREFIXES):
            reason_codes.append(f"forbidden_path:{path}")

    return ReviewDecision(allowed=not reason_codes, reason_codes=reason_codes)


def evaluate_review(
    changes: list[GeneratedChange],
    findings: list[ReviewFinding],
) -> ReviewDecision:
    """Sequence 07: convert static findings into a merge policy decision."""

    reason_codes = [finding.code for finding in findings]
    blocker_found = any(finding.severity == "blocker" for finding in findings)
    review_required = any(finding.severity == "warning" for finding in findings)

    if not changes:
        return ReviewDecision(allowed=False, reason_codes=["no_generated_changes"])

    if blocker_found:
        return ReviewDecision(allowed=False, review_required=True, reason_codes=reason_codes)

    return ReviewDecision(
        allowed=True,
        review_required=review_required,
        reason_codes=reason_codes,
    )
