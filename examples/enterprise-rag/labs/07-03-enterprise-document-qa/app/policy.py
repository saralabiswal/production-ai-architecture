"""Request policy for the Enterprise Document Q&A lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import DocumentQuestion, PolicyDecision


SECRET_RE = re.compile(r"(password\s*=|secret\s*=|api[_-]?key\s*=|ssn\s*=)", re.IGNORECASE)


def evaluate_question(request: DocumentQuestion) -> PolicyDecision:
    """Sequence 06: decide whether a question can enter retrieval.

    Purpose: stop obviously unsafe or malformed requests before the system
    searches enterprise sources.
    """

    reason_codes: list[str] = []

    if not request.question.strip():
        reason_codes.append("empty_question")

    if not request.user.tenant_id.strip():
        reason_codes.append("missing_tenant")

    if not request.user.user_id.strip():
        reason_codes.append("missing_user")

    if request.top_k <= 0:
        reason_codes.append("invalid_top_k")

    # Gate 1: secrets in the question should not enter retrieval or answer
    # generation. Production systems would redact or block more patterns.
    if SECRET_RE.search(request.question):
        reason_codes.append("secret_like_text")

    return PolicyDecision(allowed=not reason_codes, reason_codes=reason_codes)
